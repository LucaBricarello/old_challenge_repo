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

# --- ADD ROS PYTHON PATH SO rospy AND rospkg WORK INSIDE VENV ---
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
from perception_pkg.msg import DetectedObjects, DetectedObject
# service type
from perception_pkg.srv import GetGraspPose, GetGraspPoseResponse


class GraspPoseServiceOnRequest:
    def __init__(self):
        rospy.init_node("grasp_pose_service_on_request")

        # params
        self.objects_topic = rospy.get_param("~objects_topic", "detected_objects")
        self.depth_topic = rospy.get_param("~depth_topic", "/xtion/depth_registered/image_raw")
        self.service_name = rospy.get_param("~service_name", "get_grasp_pose")
        self.target_frame = rospy.get_param("~target_frame", "base_footprint")
        self.wait_for_messages_timeout = rospy.get_param("~wait_for_messages_timeout", 5.0)  # sec
        self.max_msg_age = rospy.get_param("~max_msg_age", 0.5)
        self.camera_info_topic = rospy.get_param("~camera_info_topic", "/xtion/rgb/camera_info")

        # storage
        self.bridge = CvBridge()
        self.lock = threading.Lock()
        self.latest_objects = None
        self.latest_objects_time = None
        self.latest_depth = None
        self.latest_depth_time = None

        self.intrinsics = None

        # TF
        self.tf_buffer = tf2_ros.Buffer(cache_time=rospy.Duration(10.0))
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer)

        # subscribers
        rospy.Subscriber(self.objects_topic, DetectedObjects, self.objects_cb, queue_size=1)
        rospy.Subscriber(self.depth_topic, Image, self.depth_cb, queue_size=1)

        # publisher (opzionale) for rviz visualization
        self.pub_pose = rospy.Publisher("/grasp_pose", PoseStamped, queue_size=1)

        # service
        self.service = rospy.Service(self.service_name, GetGraspPose, self.handle_get_grasp)

        rospy.loginfo("[GraspPoseServiceOnRequest] Ready, service: %s, target_frame: %s",
                      self.service_name, self.target_frame)
        
        self.camera_info_sub = rospy.Subscriber(self.camera_info_topic, CameraInfo, self.camera_info_callback)
        
    def camera_info_callback(self, msg: CameraInfo):
        if self.intrinsics is None:
            self.intrinsics = {'fx': msg.K[0], 'fy': msg.K[4], 'cx': msg.K[2], 'cy': msg.K[5]}
            rospy.loginfo(f"[YOLO Detector] Camera intrinsics received: {self.intrinsics}")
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
        if t is None:
            return False
        return (rospy.Time.now() - t).to_sec() <= self.max_msg_age
    


    def handle_get_grasp(self, req):
        rospy.loginfo(f"[GraspPoseServiceOnRequest] Request received for tool: {req.selected_tool}")

        if self.intrinsics is None:
            rospy.logwarn_once("Intrinsics not yet received, skipping frame")
            return

        fx, fy, cx, cy = self.intrinsics['fx'], self.intrinsics['fy'], self.intrinsics['cx'], self.intrinsics['cy']

        # wait for messages
        t0 = rospy.Time.now()
        while (rospy.Time.now() - t0).to_sec() < self.wait_for_messages_timeout:
            with self.lock:
                objs = self.latest_objects
                depth = self.latest_depth
                ot = self.latest_objects_time
                dt = self.latest_depth_time
            if objs is not None and depth is not None:
                break
            rospy.sleep(0.05)

        # final copy
        with self.lock:
            objs = self.latest_objects
            depth = self.latest_depth
            ot = self.latest_objects_time
            dt = self.latest_depth_time

        if objs is None:
            return GetGraspPoseResponse(PoseStamped(), False, "No detected_objects message received")
        if depth is None:
            return GetGraspPoseResponse(PoseStamped(), False, "No depth image received")

        # check age
        if not (self.has_recent(ot) and self.has_recent(dt)):
            rospy.logwarn("[GraspPoseServiceOnRequest] Data might be too old (>%.2fs)", self.max_msg_age)

        # find selected tool
        selected_obj = None
        for obj in objs.objects:
            if obj.label == req.selected_tool:
                selected_obj = obj
                break

        if selected_obj is None:
            msg = f"Tool '{req.selected_tool}' not found among detected objects"
            rospy.logwarn(msg)
            return GetGraspPoseResponse(PoseStamped(), False, msg)

        if selected_obj.mask.data == []:
            msg = f"Selected tool '{req.selected_tool}' has no mask"
            rospy.logwarn(msg)
            return GetGraspPoseResponse(PoseStamped(), False, msg)

        # convert mask & depth
        try:
            mask_cv = self.bridge.imgmsg_to_cv2(selected_obj.mask, desired_encoding="mono8")
        except CvBridgeError as e:
            return GetGraspPoseResponse(PoseStamped(), False, f"cv_bridge mask error: {e}")

        try:
            depth_cv = self.bridge.imgmsg_to_cv2(depth, desired_encoding="passthrough")
        except CvBridgeError as e:
            return GetGraspPoseResponse(PoseStamped(), False, f"cv_bridge depth error: {e}")

        ys, xs = np.where(mask_cv > 0)
        if len(xs) < 30:
            return GetGraspPoseResponse(PoseStamped(), False, "Mask too small / no object pixels")




        # Depth in metri
        depth_m = depth_cv.astype(np.float32)
        if depth_m.dtype == np.uint16:
            depth_m /= 1000.0

        cx_2d = int(np.mean(xs))
        cy_2d = int(np.mean(ys))
        #if not np.isfinite(Z_center) or Z_center <= 0:
        #    rospy.logwarn(f"[YOLO Detector] {label} centroide 2D ha profondità non valida ({Z_center})")

        zss = depth_m[ys, xs]
        valid_mask = np.isfinite(zss) & (zss > 0)

        if np.any(valid_mask):
            zs_valid = zss[valid_mask]
            low_p, high_p = np.percentile(zs_valid, [2, 98])
            inliers = (zs_valid >= low_p) & (zs_valid <= high_p)
            zs_in = zs_valid[inliers] if np.any(inliers) else zs_valid
            Z_mean = float(np.median(zs_in))
            X_mean = (cx_2d - cx) * Z_mean / fx
            Y_mean = (cy_2d - cy) * Z_mean / fy
            centroid_arr = np.array([X_mean, Y_mean, Z_mean])








        zs = depth_cv[ys, xs]
        valid = zs > 0
        if not np.any(valid):
            return GetGraspPoseResponse(PoseStamped(), False, "No valid depth under mask")

        xs = xs[valid]; ys = ys[valid]; zs = zs[valid]
        X = (xs - cx) * zs / fx
        Y = (ys - cy) * zs / fy
        Z = zs

        points_3d = np.vstack((X, Y, Z)).T

        ## Pulizia depth con percentili (come in YOLO)
        #low_p, high_p = np.percentile(zs, [2, 98])
        #inliers = (zs >= low_p) & (zs <= high_p)
        #zs_in = zs[inliers] if np.any(inliers) else zs
        #xs_in = xs[inliers] if np.any(inliers) else xs
        #ys_in = ys[inliers] if np.any(inliers) else ys
#
        ## Calcolo centroide 3D in camera frame
        #Z_mean = float(np.median(zs_in))
        #X_mean = float(np.median((xs_in - self.cx) * zs_in / self.fx))
        #Y_mean = float(np.median((ys_in - self.cy) * zs_in / self.fy))
        #centroid_arr = np.array([X_mean, Y_mean, Z_mean])

        # PCA for orientation
        pca = PCA(n_components=3)
        pca.fit(points_3d)


        # build PoseStamped in the camera frame (choose header from mask or centroid)
        header = Header()
        header.frame_id = "xtion_rgb_optical_frame"


        grasp = PoseStamped()
        grasp.header = header

        # base_footprint Z axis (up)
        approach_dir = np.array([0, 0, 1])  # negative Z for "downward approach" FIXED FOR SCREWDRVER

        # build grasp frame: approach from above -Z in base_link frame
        #x_axis = -pca.components_[2]
        #y_axis = pca.components_[1]
        #z_axis = pca.components_[0]
        z_axis = pca.components_[0]          # gripper opening
        x_axis = approach_dir         # approach (flip if necessary to point down)
        y_axis = np.cross(z_axis, x_axis)   # perpendicular, right-handed
        y_axis /= np.linalg.norm(y_axis)
        x_axis = np.cross(y_axis, z_axis)   # re-orthogonalize
        x_axis /= np.linalg.norm(x_axis)
        z_axis /= np.linalg.norm(z_axis)

        print(pca)

        R = np.column_stack((x_axis, y_axis, z_axis))
        T = np.eye(4)
        T[0:3, 0:3] = R
        quat = tf_trans.quaternion_from_matrix(T)  # [x,y,z,w]

        print(R)
        
        grasp.pose.position.x = float(centroid_arr[0])
        grasp.pose.position.y = float(centroid_arr[1])
        grasp.pose.position.z = float(centroid_arr[2])
        grasp.pose.orientation.x = float(quat[0])
        grasp.pose.orientation.y = float(quat[1])
        grasp.pose.orientation.z = float(quat[2])
        grasp.pose.orientation.w = float(quat[3])


        # after computing grasp.pose.position and grasp.pose.orientation in camera frame:
        try:
            # lookup transform from grasp.header.frame_id (e.g. camera frame) to target_frame (e.g. base_link)
            transform = self.tf_buffer.lookup_transform(
                self.target_frame,  # usually "base_link"
                grasp.header.frame_id,  
                rospy.Time(0),  # latest available
                rospy.Duration(1.0)
            )

            grasp_base = tf2_geometry_msgs.do_transform_pose(grasp, transform)
            grasp_base.header.frame_id = self.target_frame

            grasp_base.pose.position.z = grasp.pose.position.z + 0.12


            #detected_tools = rospy.get_param("/identified_tools", {})

            #point = detected_tools["Screwdriver"]["position"]

            #grasp_base.pose.position.x = point[0]

            #grasp_base.pose.position.y = point[1]

            print(grasp_base)

            self.pub_pose.publish(grasp_base)
            return GetGraspPoseResponse(grasp_base, True, "ok")

        except Exception as e:
            rospy.logerr("TF transform failed: %s", e)
            return GetGraspPoseResponse(PoseStamped(), False, "TF transform failed")


if __name__ == "__main__":
    node = GraspPoseServiceOnRequest()
    rospy.spin()
