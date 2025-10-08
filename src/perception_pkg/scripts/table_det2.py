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
import cv2
import numpy as np
from cv_bridge import CvBridge
from sensor_msgs.msg import Image, CameraInfo
from perception_pkg.srv import GetTablePlane, GetTablePlaneResponse
import message_filters

from geometry_msgs.msg import PoseStamped, PointStamped, Vector3Stamped, Vector3

import tf2_ros
import tf2_geometry_msgs


class TablePlaneNode:
    def __init__(self):
        #registering node with name table_plane_ident
        rospy.init_node("table_plane_ident")

        self.camera_info_topic = rospy.get_param('~camera_info_topic', "/xtion/rgb/camera_info")

        self.bridge = CvBridge()
        self.intrinsics = None
        self.depth_img = None
        self.mask_obj = None

        #subscriber to camera info (needed for intrisic info of the cam)
        # Subscriber per CameraInfo (adjustment)
        self.camera_info_sub = rospy.Subscriber(self.camera_info_topic, CameraInfo, self.camera_info_callback)
        self.intrinsics = None  # Initialization of fx, fy, cx, cy
        rospy.Subscriber("/grasp/mask", Image, self.mask_callback, queue_size=1)

        # service
        self.service = rospy.Service("get_table_plane", GetTablePlane, self.plane_computation_srv)

        rospy.loginfo("TableBoundingBoxNode ready, waiting for service calls...")

        rgb_sub = message_filters.Subscriber("/xtion/rgb/image_raw", Image)
        depth_sub = message_filters.Subscriber("/xtion/depth_registered/image_raw", Image)
        ts = message_filters.ApproximateTimeSynchronizer([rgb_sub, depth_sub], 10, 0.1)
        ts.registerCallback(self.image_callback)

    def camera_info_callback(self, msg: CameraInfo):
        if self.intrinsics is None:
            self.intrinsics = {
                'fx': msg.K[0],
                'fy': msg.K[4],
                'cx': msg.K[2],
                'cy': msg.K[5]
            }
            rospy.loginfo(f"Camera intrinsics received: {self.intrinsics}")
            # Unsubscribe after adjustment
            self.camera_info_sub.unregister()

    def image_callback(self, rgb_msg, depth_msg):
        
        #if we still do not have camera intrinsic info error
        if self.intrinsics is None:
            rospy.logwarn("Intrinsics not yet received, not possible to compute table plane")
            return

        self.rgb_msg = rgb_msg
        self.depth_img = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")

    def mask_callback(self, mask_msg):
        # conversione: supponiamo che la maschera sia mono8 (pixel 0 = background, >0 = oggetto)
        self.mask_obj = self.bridge.imgmsg_to_cv2(mask_msg, desired_encoding="mono8")

    def fit_plane_ransac(self, pts, threshold=0.01, max_iterations=1000):
        """
        RANSAC per stimare un piano da un insieme di punti 3D.
        Ritorna: normale n, coefficiente d, lista di inliers
        """
        best_inliers = []
        best_n = None
        best_d = None

        n_points = pts.shape[0]
        if n_points < 3:
            return None, None, []

        for _ in range(max_iterations):
            # scegli 3 punti random
            idx = np.random.choice(n_points, 3, replace=False)
            p1, p2, p3 = pts[idx]

            # normale
            v1 = p2 - p1
            v2 = p3 - p1
            n = np.cross(v1, v2)
            if np.linalg.norm(n) < 1e-6:
                continue
            n = n / np.linalg.norm(n)

            # equazione piano: n·p + d = 0
            d = -np.dot(n, p1)

            # distanza di tutti i punti dal piano
            dist = np.abs(pts.dot(n) + d)

            # inliers = punti vicini al piano
            inliers = np.where(dist < threshold)[0]

            if len(inliers) > len(best_inliers):
                best_inliers = inliers
                best_n = n
                best_d = d

        if best_n is None:
            return None, None, []

        return best_n, best_d, best_inliers


    def plane_computation_srv(self, req):

        # 2. creo mask tavolo (background) rimuovendo mask oggetti
        mask_bg = (self.mask_obj == 0) & (self.depth_img > 0)

        # 3. ricavo coordinate pixel validi
        h, w = self.depth_img.shape
        ys, xs = np.meshgrid(np.arange(h), np.arange(w), indexing="ij")

        xs = xs[mask_bg]
        ys = ys[mask_bg]
        zs = self.depth_img[mask_bg]

        # 4. pixel -> 3D con intrinsics
        fx, fy, cx, cy = self.intrinsics["fx"], self.intrinsics["fy"], self.intrinsics["cx"], self.intrinsics["cy"]
        X = (xs - cx) * zs / fx
        Y = (ys - cy) * zs / fy
        Z = zs

        # ora hai "pts": cloud 3D del tavolo senza gli oggetti
        pts = np.vstack((X, Y, Z)).T

        # da qui puoi fare RANSAC per stimare il piano
        n, d, inliers = self.fit_plane_ransac(pts)
        if n is None:
            rospy.logwarn("Nessun piano trovato")
            return

        rospy.loginfo("Piano trovato: normale %s, d=%.3f", n, d)

        # in pts hai tutti i punti del tavolo (mask_bg)
        inlier_pts = pts[inliers]
        centroid = inlier_pts.mean(axis=0)  # punto medio dei punti inlier


        tf_buffer = tf2_ros.Buffer()
        tf_listener = tf2_ros.TransformListener(tf_buffer)

        # supponiamo che il centro sia in frame camera
        centro_cam = PointStamped()
        centro_cam.header.frame_id = self.rgb_msg.header.frame_id
        centro_cam.header.stamp = rospy.Time(0)
        centro_cam.point.x = centroid[0]
        centro_cam.point.y = centroid[1]
        centro_cam.point.z = centroid[2]

        try:
            centro_base = tf_buffer.transform(centro_cam, "base_link", rospy.Duration(1.0))
        except Exception as e:
            rospy.logerr(f"TF transform failed: {e}")

        normal_cam = Vector3Stamped()
        normal_cam.header.frame_id = self.rgb_msg.header.frame_id
        normal_cam.vector.x = n[0]
        normal_cam.vector.y = n[1]
        normal_cam.vector.z = n[2]

        normal_base = tf_buffer.transform(normal_cam, "base_link", rospy.Duration(1.0))
        n_base = np.array([normal_base.vector.x,
                        normal_base.vector.y,
                        normal_base.vector.z])

        d_base = -np.dot(n_base, np.array([centro_base.point.x,
                                   centro_base.point.y,
                                   centro_base.point.z]))

        # crea la normale come Vector3
        normal_msg = Vector3()
        normal_msg.x = float(n_base[0])
        normal_msg.y = float(n_base[1])
        normal_msg.z = float(n_base[2])

        # coefficiente d come float
        d_val = float(d_base)

        # centro del tavolo come Point
        centroid_msg = Vector3()
        centroid_msg.x = centro_base.point.x
        centroid_msg.y = centro_base.point.y
        centroid_msg.z = centro_base.point.z - 0.02

        #DEVE FARE IN MODO CHE VENGA RITORNATO DAL SERVIZIO
        return GetTablePlaneResponse(normal_msg, d_val, centroid_msg)

if __name__ == "__main__":
    node = TablePlaneNode()
    rospy.spin()
    cv2.destroyAllWindows()
