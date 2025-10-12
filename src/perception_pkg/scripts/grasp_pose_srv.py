#!/usr/bin/env python3
import os
import sys

# --- FORCE USE OF VIRTUAL ENV ---
pkg_path = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
venv_python = os.path.join(pkg_path, ".pvenv/bin/python")

if not os.path.exists(venv_python):
    print(f"[ERROR] Virtualenv not found at {venv_python}")
    sys.exit(1)

if sys.executable != venv_python:
    os.execv(venv_python, [venv_python] + sys.argv)

# --- ADD ROS PYTHON PATH ---
ros_python_path = "/opt/ros/noetic/lib/python3/dist-packages"
if ros_python_path not in sys.path:
    sys.path.insert(0, ros_python_path)

import rospy
import threading
import numpy as np
from cv_bridge import CvBridge, CvBridgeError
from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PoseStamped, PointStamped
from std_msgs.msg import Header
from sklearn.decomposition import PCA
import tf.transformations as tf_trans
import tf2_ros
import tf2_geometry_msgs

# custom msgs
from perception_pkg.msg import DetectedObjects
from perception_pkg.srv import GetGraspPose, GetGraspPoseResponse


class GraspPoseServiceOnRequest:
    def __init__(self):
        rospy.init_node("grasp_pose_service_on_request")

        # --- Parameters ---
        self.objects_topic = rospy.get_param("~objects_topic", "detected_objects")
        self.depth_topic = rospy.get_param("~depth_topic", "/xtion/depth_registered/image_raw")
        self.camera_info_topic = rospy.get_param("~camera_info_topic", "/xtion/rgb/camera_info")
        self.target_frame = rospy.get_param("~target_frame", "base_footprint")
        self.z_height_offset = rospy.get_param("~z_height_offset", 0.15)
        self.service_name = rospy.get_param("~service_name", "get_grasp_pose")
        self.max_msg_age = rospy.get_param("~max_msg_age", 0.5)
        self.wait_for_messages_timeout = rospy.get_param("~wait_for_messages_timeout", 5.0)

        # --- Internal state ---
        self.bridge = CvBridge()
        self.lock = threading.Lock()
        self.latest_objects = None
        self.latest_depth = None
        self.latest_objects_time = None
        self.latest_depth_time = None
        self.intrinsics = None

        # --- TF ---
        self.tf_buffer = tf2_ros.Buffer(cache_time=rospy.Duration(10.0))
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer)

        # --- Subscribers ---
        rospy.Subscriber(self.objects_topic, DetectedObjects, self.objects_cb, queue_size=1)
        rospy.Subscriber(self.depth_topic, Image, self.depth_cb, queue_size=1)
        self.camera_info_sub = rospy.Subscriber(self.camera_info_topic, CameraInfo, self.camera_info_callback)

        # --- Publisher (RViz optional) ---
        self.pub_pose = rospy.Publisher("/grasp_pose", PoseStamped, queue_size=1)
        self.pub_centroid = rospy.Publisher("/grasp_centroid", PointStamped, queue_size=1)

        # --- Service ---
        self.service = rospy.Service(self.service_name, GetGraspPose, self.handle_get_grasp)

        rospy.loginfo(f"[GraspPoseServiceOnRequest] Ready. Service: {self.service_name}, Target frame: {self.target_frame}")

    # ----------------------------------------------------------------------
    def camera_info_callback(self, msg: CameraInfo):
        if self.intrinsics is None:
            self.intrinsics = {'fx': msg.K[0], 'fy': msg.K[4], 'cx': msg.K[2], 'cy': msg.K[5]}
            rospy.loginfo(f"[GraspPoseServiceOnRequest] Camera intrinsics received: {self.intrinsics}")
            self.camera_info_sub.unregister()

    def objects_cb(self, msg):
        with self.lock:
            self.latest_objects = msg
            self.latest_objects_time = rospy.Time.now()

    def depth_cb(self, msg):
        with self.lock:
            self.latest_depth = msg
            self.latest_depth_time = rospy.Time.now()

    def has_recent(self, t):
        return t is not None and (rospy.Time.now() - t).to_sec() <= self.max_msg_age

    # ----------------------------------------------------------------------
    def handle_get_grasp(self, req):
        rospy.loginfo(f"[GraspPoseServiceOnRequest] Request for tool: {req.selected_tool}")

        if self.intrinsics is None:
            return GetGraspPoseResponse(PoseStamped(), False, "Camera intrinsics not received yet")

        fx, fy, cx, cy = self.intrinsics['fx'], self.intrinsics['fy'], self.intrinsics['cx'], self.intrinsics['cy']

        # Wait for data
        t0 = rospy.Time.now()
        while (rospy.Time.now() - t0).to_sec() < self.wait_for_messages_timeout:
            with self.lock:
                objs = self.latest_objects
                depth = self.latest_depth
                ot, dt = self.latest_objects_time, self.latest_depth_time
            if objs and depth:
                break
            rospy.sleep(0.05)

        if objs is None or depth is None:
            return GetGraspPoseResponse(PoseStamped(), False, "No detection/depth received")

        # Find target object
        selected_obj = next((o for o in objs.objects if o.label.lower() == req.selected_tool.lower()), None)
        if selected_obj is None:
            msg = f"Tool '{req.selected_tool}' not found among detected objects"
            rospy.logwarn(msg)
            return GetGraspPoseResponse(PoseStamped(), False, msg)

        # Convert mask and depth
        try:
            mask_cv = self.bridge.imgmsg_to_cv2(selected_obj.mask, desired_encoding="mono8")
            depth_cv = self.bridge.imgmsg_to_cv2(depth, desired_encoding="passthrough")
        except CvBridgeError as e:
            return GetGraspPoseResponse(PoseStamped(), False, f"cv_bridge error: {e}")

        ys, xs = np.where(mask_cv > 0)
        if len(xs) < 30:
            return GetGraspPoseResponse(PoseStamped(), False, "Mask too small / no object pixels")

        depth_m = depth_cv.astype(np.float32)
        if depth_cv.dtype == np.uint16:
            depth_m /= 1000.0

        # --- Centroid computation ---
        zs = depth_m[ys, xs]
        valid_mask = np.isfinite(zs) & (zs > 0)
        if not np.any(valid_mask):
            return GetGraspPoseResponse(PoseStamped(), False, "No valid depth under mask")

        zs_valid = zs[valid_mask]
        low_p, high_p = np.percentile(zs_valid, [2, 98])
        inliers = (zs_valid >= low_p) & (zs_valid <= high_p)
        zs_in = zs_valid[inliers] if np.any(inliers) else zs_valid

        Z_mean = float(np.median(zs_in))
        cx_2d, cy_2d = int(np.mean(xs)), int(np.mean(ys))
        X_mean = (cx_2d - cx) * Z_mean / fx
        Y_mean = (cy_2d - cy) * Z_mean / fy

        centroid_cam = PointStamped()
        centroid_cam.header.frame_id = "xtion_rgb_optical_frame"
        centroid_cam.header.stamp = rospy.Time.now()
        centroid_cam.point.x, centroid_cam.point.y, centroid_cam.point.z = X_mean, Y_mean, Z_mean

        # --- Transform centroid to base_footprint ---
        try:
            centroid_base = self.tf_buffer.transform(centroid_cam, self.target_frame, rospy.Duration(1.0))
            self.pub_centroid.publish(centroid_base)
            rospy.loginfo(f"[GraspPoseServiceOnRequest] Centroid in {self.target_frame}: "
                          f"({centroid_base.point.x:.3f}, {centroid_base.point.y:.3f}, {centroid_base.point.z:.3f})")
        except Exception as e:
            return GetGraspPoseResponse(PoseStamped(), False, f"TF transform failed for centroid: {e}")

        # --- PCA for orientation ---
        Xs = (xs[valid_mask] - cx) * zs_valid / fx
        Ys = (ys[valid_mask] - cy) * zs_valid / fy
        points_3d = np.vstack((Xs, Ys, zs_valid)).T
        if points_3d.shape[0] < 5:
            return GetGraspPoseResponse(PoseStamped(), False, "Too few valid points for PCA")

        pca = PCA(n_components=3)
        pca.fit(points_3d)

        approach_dir_base = np.array([0, 0, -1])  # negative Z for "downward approach" FIXED FOR SCREWDRVER

        # Transform approach_dir_base into camera frame
        transform = self.tf_buffer.lookup_transform("xtion_rgb_optical_frame",
                                                    self.target_frame,
                                                    rospy.Time(0),
                                                    rospy.Duration(1.0))
        # Rotation part of the transform
        q = transform.transform.rotation
        Rmat = tf_trans.quaternion_matrix([q.x, q.y, q.z, q.w])[:3, :3]
        approach_dir_camera = Rmat.dot(approach_dir_base)

        z_axis = pca.components_[0]          # gripper opening
        x_axis = approach_dir_camera         # approach (flip if necessary to point down)
        y_axis = np.cross(z_axis, x_axis)   # perpendicular, right-handed
        x_axis = np.cross(y_axis, z_axis)   # re-orthogonalize
        x_axis /= np.linalg.norm(x_axis)
        z_axis /= np.linalg.norm(z_axis)

        for a in (x_axis, y_axis, z_axis):
            a /= np.linalg.norm(a)
        R = np.column_stack((x_axis, y_axis, z_axis))
        T = np.eye(4)
        T[0:3, 0:3] = R
        quat = tf_trans.quaternion_from_matrix(T)  # [x,y,z,w]

        # --- Build pose in camera frame ---
        grasp_cam = PoseStamped()
        grasp_cam.header.frame_id = "xtion_rgb_optical_frame"
        grasp_cam.header.stamp = rospy.Time.now()
        grasp_cam.pose.position.x = X_mean
        grasp_cam.pose.position.y = Y_mean
        grasp_cam.pose.position.z = Z_mean
        grasp_cam.pose.orientation.x = float(quat[0])
        grasp_cam.pose.orientation.y = float(quat[1])
        grasp_cam.pose.orientation.z = float(quat[2])
        grasp_cam.pose.orientation.w = float(quat[3])

        # --- Transform to base_footprint ---
        try:
            transform = self.tf_buffer.lookup_transform(self.target_frame, grasp_cam.header.frame_id, rospy.Time(0), rospy.Duration(1.0))
            grasp_base = tf2_geometry_msgs.do_transform_pose(grasp_cam, transform)
            grasp_base.pose.position.z += self.z_height_offset

            print(grasp_base)
            self.pub_pose.publish(grasp_base)
            rospy.loginfo(f"[GraspPoseServiceOnRequest] Grasp pose in {self.target_frame}: "
                          f"pos=({grasp_base.pose.position.x:.3f}, {grasp_base.pose.position.y:.3f}, {grasp_base.pose.position.z:.3f})")

            return GetGraspPoseResponse(grasp_base, True, "ok")

        except Exception as e:
            rospy.logerr(f"TF transform failed for grasp pose: {e}")
            return GetGraspPoseResponse(PoseStamped(), False, f"TF transform failed: {e}")


if __name__ == "__main__":
    try:
        node = GraspPoseServiceOnRequest()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
