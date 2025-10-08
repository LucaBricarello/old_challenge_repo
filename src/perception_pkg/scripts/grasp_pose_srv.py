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
from sensor_msgs.msg import Image
from geometry_msgs.msg import PoseStamped, PointStamped
from std_msgs.msg import Header
from sklearn.decomposition import PCA
import tf.transformations as tf_trans

import tf2_ros
import tf2_geometry_msgs

# service type (change package name if needed)
from perception_pkg.srv import GetGraspPose, GetGraspPoseResponse


class GraspPoseServiceOnRequest:
    def __init__(self):
        rospy.init_node("grasp_pose_service_on_request")

        # params
        self.mask_topic = rospy.get_param("~mask_topic", "/grasp/mask")
        self.depth_topic = rospy.get_param("~depth_topic", "/xtion/depth_registered/image_raw")
        self.centroid_topic = rospy.get_param("~centroid_topic", "/grasp/centroid")
        self.service_name = rospy.get_param("~service_name", "get_grasp_pose")
        self.target_frame = rospy.get_param("~target_frame", "base_footprint")
        self.wait_for_messages_timeout = rospy.get_param("~wait_for_messages_timeout", 5.0)  # sec
        self.max_msg_age = rospy.get_param("~max_msg_age", 0.5)  # acceptable age (s) of stored messages
        self.fx = rospy.get_param("~fx", 525.0)
        self.fy = rospy.get_param("~fy", 525.0)
        self.cx = rospy.get_param("~cx", 319.5)
        self.cy = rospy.get_param("~cy", 239.5)


        # storage for latest messages
        self.bridge = CvBridge()
        self.lock = threading.Lock()
        self.latest_mask = None        # sensor_msgs/Image
        self.latest_depth = None       # sensor_msgs/Image
        self.latest_centroid = None    # geometry_msgs/PointStamped
        self.latest_mask_time = None
        self.latest_depth_time = None
        self.latest_centroid_time = None

        # TF
        self.tf_buffer = tf2_ros.Buffer(cache_time=rospy.Duration(10.0))
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer)

        # subscribers (just store last messages; do not compute)
        rospy.Subscriber(self.mask_topic, Image, self.mask_cb, queue_size=1)
        rospy.Subscriber(self.depth_topic, Image, self.depth_cb, queue_size=1)
        rospy.Subscriber(self.centroid_topic, PointStamped, self.centroid_cb, queue_size=1)

        # optional publisher for backwards compatibility
        self.pub_pose = rospy.Publisher("/grasp_pose", PoseStamped, queue_size=1)

        # service
        self.service = rospy.Service(self.service_name, GetGraspPose, self.handle_get_grasp)

        rospy.loginfo("[GraspPoseServiceOnRequest] Ready, service: %s, target_frame: %s", self.service_name, self.target_frame)

    # subscribers just store last message + timestamp
    def mask_cb(self, msg):
        with self.lock:
            self.latest_mask = msg
            self.latest_mask_time = rospy.Time.now()

    def depth_cb(self, msg):
        with self.lock:
            self.latest_depth = msg
            self.latest_depth_time = rospy.Time.now()

    def centroid_cb(self, msg):
        with self.lock:
            self.latest_centroid = msg
            self.latest_centroid_time = rospy.Time.now()

    def has_recent(self, t):
        if t is None:
            return False
        return (rospy.Time.now() - t).to_sec() <= self.max_msg_age

    def handle_get_grasp(self, req):
        rospy.loginfo("[GraspPoseServiceOnRequest] Service called, computing grasp pose on demand...")

        # wait up to wait_for_messages_timeout for at least mask+depth to be available
        t0 = rospy.Time.now()
        while (rospy.Time.now() - t0).to_sec() < self.wait_for_messages_timeout:
            with self.lock:
                mask = self.latest_mask
                depth = self.latest_depth
                centroid = self.latest_centroid
                mt = self.latest_mask_time
                dt = self.latest_depth_time
                ct = self.latest_centroid_time
            if mask is not None and depth is not None:
                break
            rospy.sleep(0.05)

        # final copy
        with self.lock:
            mask = self.latest_mask
            depth = self.latest_depth
            centroid = self.latest_centroid
            mt = self.latest_mask_time
            dt = self.latest_depth_time
            ct = self.latest_centroid_time

        if mask is None or depth is None:
            msg = "No mask or depth available"
            rospy.logwarn("[GraspPoseServiceOnRequest] " + msg)
            return GetGraspPoseResponse(PoseStamped(), False, msg)

        # check message age
        if not (self.has_recent(mt) and self.has_recent(dt)):
            rospy.logwarn("[GraspPoseServiceOnRequest] Latest mask/depth are older than max_msg_age (%.2fs)", self.max_msg_age)
            # continue attempt but warn

        # convert mask and depth to numpy
        try:
            mask_cv = self.bridge.imgmsg_to_cv2(mask, desired_encoding="mono8")
        except CvBridgeError as e:
            rospy.logerr("[GraspPoseServiceOnRequest] cv_bridge mask error: %s", e)
            return GetGraspPoseResponse(PoseStamped(), False, "cv_bridge mask error")

        try:
            depth_cv = self.bridge.imgmsg_to_cv2(depth, desired_encoding="passthrough")
        except CvBridgeError as e:
            rospy.logerr("[GraspPoseServiceOnRequest] cv_bridge depth error: %s", e)
            return GetGraspPoseResponse(PoseStamped(), False, "cv_bridge depth error")

        ys, xs = np.where(mask_cv > 0)
        if len(xs) < 30:
            msg = "Mask too small / no object pixels"
            rospy.logwarn("[GraspPoseServiceOnRequest] " + msg)
            return GetGraspPoseResponse(PoseStamped(), False, msg)

        zs = depth_cv[ys, xs]
        valid = zs > 0
        if not np.any(valid):
            msg = "No valid depth under mask"
            rospy.logwarn("[GraspPoseServiceOnRequest] " + msg)
            return GetGraspPoseResponse(PoseStamped(), False, msg)

        xs = xs[valid]; ys = ys[valid]; zs = zs[valid]

        # compute 3D points in camera frame (assume mask and depth are aligned)
        X = (xs - self.cx) * zs / self.fx
        Y = (ys - self.cy) * zs / self.fy
        Z = zs

        points_3d = np.vstack((X, Y, Z)).T

        # centroid from masked points
        # centroid_arr = points_3d.mean(axis=0)
        centroid_arr = np.array([X.mean(), Y.mean(), Z.mean()])

        # PCA for orientation
        pca = PCA(n_components=3)
        pca.fit(points_3d)


        # build PoseStamped in the camera frame (choose header from mask or centroid)
        header = Header()
        if centroid is not None and self.has_recent(ct):
            header = centroid.header
        else:
            header = mask.header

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

            print(grasp_base)

            self.pub_pose.publish(grasp_base)
            return GetGraspPoseResponse(grasp_base, True, "ok")

        except Exception as e:
            rospy.logerr("TF transform failed: %s", e)
            return GetGraspPoseResponse(PoseStamped(), False, "TF transform failed")


if __name__ == "__main__":
    node = GraspPoseServiceOnRequest()
    rospy.spin()
