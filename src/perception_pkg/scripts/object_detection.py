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
import cv2
import rospkg
import numpy as np
from ultralytics import YOLO
from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PointStamped
from cv_bridge import CvBridge
import tf2_ros
import tf2_geometry_msgs
from perception_pkg.msg import DetectedObject, DetectedObjects

last_timestamp_computation = 0.0
object_list = ['screwdriver', 'hammer', 'wrench', 'plier']


class YoloDetectorNode:
    def __init__(self):
        pkg_path = rospkg.RosPack().get_path("perception_pkg")
        model_path = rospy.get_param("~model_path", os.path.join(pkg_path, "best.pt"))
        self.conf_thres = rospy.get_param("~conf_threshold", 0.5)
        self.show_window = rospy.get_param("~show_window", False)
        self.camera_info_topic = rospy.get_param("~camera_info_topic", "/xtion/rgb/camera_info")
        self.camera_frame = rospy.get_param("~camera_frame", "xtion_rgb_optical_frame")
        self.target_frame = rospy.get_param("~target_frame", "base_footprint")

        rospy.loginfo(f"[YOLO Detector] Loading model {model_path} on CPU...")
        self.model = YOLO(model_path)
        self.device = "cpu"

        self.bridge = CvBridge()
        self.pub_custom = rospy.Publisher("detected_objects", DetectedObjects, queue_size=1)

        self.intrinsics = None
        self.depth_img = None
        self.identified_tools = {}
        rospy.set_param("/identified_tools", {})

        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer)

        rospy.Subscriber("/xtion/rgb/image_raw", Image, self.image_callback, queue_size=1)
        rospy.Subscriber("/xtion/depth_registered/image_raw", Image, self.depth_callback, queue_size=1)
        self.camera_info_sub = rospy.Subscriber(self.camera_info_topic, CameraInfo, self.camera_info_callback)

    def camera_info_callback(self, msg: CameraInfo):
        if self.intrinsics is None:
            self.intrinsics = {'fx': msg.K[0], 'fy': msg.K[4], 'cx': msg.K[2], 'cy': msg.K[5]}
            rospy.loginfo(f"[YOLO Detector] Camera intrinsics received: {self.intrinsics}")
            self.camera_info_sub.unregister()

    def depth_callback(self, msg):
        try:
            self.depth_img = self.bridge.imgmsg_to_cv2(msg, desired_encoding="passthrough")
        except Exception as e:
            rospy.logwarn(f"[YOLO Detector] Depth conversion error: {e}")

    def sample_depth(self, depth, x, y, initial_radius=3, max_radius=51, step=4):
        h, w = depth.shape
        for r in range(initial_radius, max_radius + 1, step):
            x0 = max(0, x - r); x1 = min(w, x + r + 1)
            y0 = max(0, y - r); y1 = min(h, y + r + 1)
            patch = depth[y0:y1, x0:x1]
            valid = patch[np.isfinite(patch) & (patch > 0)]
            if valid.size > 0:
                return float(np.median(valid))
        ys_all, xs_all = np.where(np.isfinite(depth) & (depth > 0))
        if ys_all.size == 0:
            return float('nan')
        d2 = (xs_all - x)**2 + (ys_all - y)**2
        idx = np.argmin(d2)
        return float(depth[ys_all[idx], xs_all[idx]])

    def image_callback(self, rgb_msg):
        global last_timestamp_computation
        if self.intrinsics is None:
            rospy.logwarn_once("Intrinsics not yet received, skipping frame")
            return
        if self.depth_img is None:
            rospy.logwarn_once("Depth image not yet received, skipping frame")
            return

        actual_timestamp = rospy.get_time()
        if (actual_timestamp - last_timestamp_computation) < 0.5:
            return
        last_timestamp_computation = actual_timestamp

        try:
            cv_img = self.bridge.imgmsg_to_cv2(rgb_msg, desired_encoding="bgr8")
            results = self.model.predict(source=cv_img, device=self.device, conf=self.conf_thres, imgsz=640, verbose=False)
            annotated = cv_img.copy()
            detected_objects_msg = DetectedObjects()
            detected_objects_msg.header = rgb_msg.header

            # Depth in metri
            depth_m = self.depth_img.astype(np.float32)
            if self.depth_img.dtype == np.uint16:
                depth_m /= 1000.0

            fx, fy, cx, cy = self.intrinsics['fx'], self.intrinsics['fy'], self.intrinsics['cx'], self.intrinsics['cy']

            for r in results:
                for i, box in enumerate(r.boxes):
                    cls_id = int(box.cls)
                    score = float(box.conf)
                    label = self.model.names[cls_id]

                    obj_msg = DetectedObject()
                    obj_msg.label = label
                    obj_msg.confidence = score
                    obj_msg.index_cls = cls_id

                    if r.masks is not None:
                        mask = (r.masks.data[i].cpu().numpy() > 0.5).astype(np.uint8)
                        mask_msg = self.bridge.cv2_to_imgmsg(mask * 255, encoding="mono8")
                        mask_msg.header = rgb_msg.header
                        obj_msg.mask = mask_msg

                        ys, xs = np.where(mask > 0)
                        if len(xs) > 0:
                            cx_2d = int(np.mean(xs))
                            cy_2d = int(np.mean(ys))
                            cv2.circle(annotated, (cx_2d, cy_2d), 5, (0, 0, 0), -1)  # nero

                            Z_center = self.sample_depth(depth_m, cx_2d, cy_2d)
                            if not np.isfinite(Z_center) or Z_center <= 0:
                                rospy.logwarn(f"[YOLO Detector] {label} centroide 2D ha profondità non valida ({Z_center})")
                                continue

                            zs = depth_m[ys, xs]
                            valid_mask = np.isfinite(zs) & (zs > 0)
                            if np.any(valid_mask):
                                zs_valid = zs[valid_mask]
                                low_p, high_p = np.percentile(zs_valid, [2, 98])
                                inliers = (zs_valid >= low_p) & (zs_valid <= high_p)
                                zs_in = zs_valid[inliers] if np.any(inliers) else zs_valid
                                Z_mean = float(np.median(zs_in))
                                X_mean = (cx_2d - cx) * Z_mean / fx
                                Y_mean = (cy_2d - cy) * Z_mean / fy
                                centroid_3d = np.array([X_mean, Y_mean, Z_mean])

                                # Trasforma in base
                                centroid_cam = PointStamped()
                                centroid_cam.header.frame_id = self.camera_frame
                                centroid_cam.header.stamp = rgb_msg.header.stamp
                                centroid_cam.point.x = float(centroid_3d[0])
                                centroid_cam.point.y = float(centroid_3d[1])
                                centroid_cam.point.z = float(centroid_3d[2])

                                try:
                                    centroid_base = self.tf_buffer.transform(
                                        centroid_cam, self.target_frame, timeout=rospy.Duration(0.5)
                                    )
                                    obj_msg.position = centroid_base
                                    rospy.loginfo(f"[YOLO Detector] {label} centroid base: "
                                                  f"({centroid_base.point.x:.3f}, "
                                                  f"{centroid_base.point.y:.3f}, "
                                                  f"{centroid_base.point.z:.3f})")

                                    # salva su param server
                                    if label not in self.identified_tools:
                                        self.identified_tools[label] = {
                                            "position": [
                                                centroid_base.point.x,
                                                centroid_base.point.y,
                                                centroid_base.point.z
                                            ],
                                            "frame_id": centroid_base.header.frame_id
                                        }
                                        rospy.set_param("/identified_tools", self.identified_tools)

                                    # proietta 3D su immagine
                                    cx3 = int((centroid_3d[0] * fx / centroid_3d[2]) + cx)
                                    cy3 = int((centroid_3d[1] * fy / centroid_3d[2]) + cy)
                                    cv2.circle(annotated, (cx3, cy3), 6, (255, 0, 0), -1)  # blu

                                except Exception as e:
                                    rospy.logwarn(f"[YOLO Detector] TF transform failed: {e}")

                        contours, _ = cv2.findContours((mask * 255).astype(np.uint8),
                                                       cv2.RETR_EXTERNAL,
                                                       cv2.CHAIN_APPROX_SIMPLE)
                        cv2.drawContours(annotated, contours, -1, (0, 0, 255), 2)

                    xyxy = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = xyxy
                    cv2.rectangle(annotated, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                    cv2.putText(annotated, f"{label} {score:.2f}",
                                (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX,
                                0.6, (0, 255, 0), 2)

                    detected_objects_msg.objects.append(obj_msg)

            self.pub_custom.publish(detected_objects_msg)

            if self.show_window:
                cv2.imshow("YOLO Detections + Centroids", annotated)
                cv2.waitKey(1)

        except Exception as e:
            rospy.logerr(f"[YOLO Detector] Error during inference: {e}")


if __name__ == "__main__":
    rospy.init_node("yolo_detector")
    node = YoloDetectorNode()
    rospy.loginfo("[YOLO Detector] Node started, waiting for images...")
    rospy.spin()
    cv2.destroyAllWindows()

