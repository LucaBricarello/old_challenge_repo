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
import torch
import cv2
import numpy as np
from ultralytics import YOLO
from sensor_msgs.msg import Image, CameraInfo
from vision_msgs.msg import Detection2DArray, Detection2D, ObjectHypothesisWithPose
from geometry_msgs.msg import PoseStamped, PointStamped
from cv_bridge import CvBridge
import message_filters

# Variabile globale per gestire il rate di inferenza
last_timestamp_computation = 0.0


class YoloDetectorNode:
    def __init__(self):
        # --- Parametri ---
        model_path = rospy.get_param("~model_path", "best.pt")
        self.conf_thres = rospy.get_param("~conf_threshold", 0.5)
        self.show_window = rospy.get_param("~show_window", True)
        self.camera_info_topic = rospy.get_param("~camera_info_topic", "/xtion/rgb/camera_info")

        rospy.loginfo(f"[YOLO Detector] Loading model {model_path} on CPU...")
        self.model = YOLO(model_path)
        self.device = "cpu"

        self.bridge = CvBridge()

        # --- Publisher ---
        self.pub_detections = rospy.Publisher("detections", Detection2DArray, queue_size=1)
        self.pub_pose = rospy.Publisher("object_poses", PoseStamped, queue_size=1)
        self.pub_mask = rospy.Publisher("grasp/mask", Image, queue_size=1)
        self.pub_centroid = rospy.Publisher("grasp/centroid", PointStamped, queue_size=1)

        # --- CameraInfo ---
        self.camera_info_sub = rospy.Subscriber(self.camera_info_topic, CameraInfo, self.camera_info_callback)
        self.intrinsics = None  # fx, fy, cx, cy

        # --- Subscribers sincronizzati RGB + Depth ---
        rgb_sub = message_filters.Subscriber("/xtion/rgb/image_raw", Image, queue_size=1)
        depth_sub = message_filters.Subscriber("/xtion/depth_registered/image_raw", Image, queue_size=1)
        ts = message_filters.ApproximateTimeSynchronizer([rgb_sub, depth_sub], queue_size=1, slop=0.1)
        ts.registerCallback(self.image_callback)

    def camera_info_callback(self, msg: CameraInfo):
        if self.intrinsics is None:
            self.intrinsics = {
                'fx': msg.K[0],
                'fy': msg.K[4],
                'cx': msg.K[2],
                'cy': msg.K[5]
            }
            rospy.loginfo(f"[YOLO Detector] Camera intrinsics received: {self.intrinsics}")
            self.camera_info_sub.unregister()  # Ricevuto una volta sola

    def image_callback(self, rgb_msg, depth_msg):
        global last_timestamp_computation

        if self.intrinsics is None:
            rospy.logwarn_once("Intrinsics not yet received, skipping frame")
            return

        actual_timestamp = rospy.get_time()

        # Elabora solo 1 frame al secondo
        if (actual_timestamp - last_timestamp_computation) < 1.0:
            return

        # Aggiorna il timestamp per la prossima elaborazione
        last_timestamp_computation = actual_timestamp
        rospy.loginfo(f"[YOLO Detector] Processing frame at {actual_timestamp:.2f}s")

        try:
            # Conversione immagini
            cv_img = self.bridge.imgmsg_to_cv2(rgb_msg, desired_encoding="bgr8")
            depth_img = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")

            # Inference YOLO
            results = self.model.predict(
                source=cv_img,
                device=self.device,
                conf=self.conf_thres,
                imgsz=640,
                verbose=False,
            )

            det_array = Detection2DArray()
            det_array.header = rgb_msg.header
            annotated = cv_img.copy()

            for r in results:
                for i, box in enumerate(r.boxes):
                    det = Detection2D()
                    det.header = rgb_msg.header

                    cls_id = int(box.cls)
                    score = float(box.conf)
                    label = self.model.names[cls_id]

                    hyp = ObjectHypothesisWithPose()
                    hyp.id = cls_id
                    hyp.score = score
                    det.results.append(hyp)

                    # Bounding box
                    xyxy = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = xyxy
                    det.bbox.center.x = float((x1 + x2) / 2.0)
                    det.bbox.center.y = float((y1 + y2) / 2.0)
                    det.bbox.size_x = float(x2 - x1)
                    det.bbox.size_y = float(y2 - y1)

                    det_array.detections.append(det)

                    # --- Masks (solo se modello di segmentation) ---
                    if r.masks is not None:
                        mask = (r.masks.data[i].cpu().numpy() > 0.5).astype(np.uint8)

                        # Pubblica mask
                        mask_msg = self.bridge.cv2_to_imgmsg(mask * 255, encoding="mono8")
                        mask_msg.header = rgb_msg.header
                        self.pub_mask.publish(mask_msg)

                        # Estrai punti validi
                        ys, xs = np.where(mask > 0)
                        if len(xs) > 0:
                            zs = depth_img[ys, xs]
                            valid = zs > 0
                            if np.any(valid):
                                xs = xs[valid]
                                ys = ys[valid]
                                zs = zs[valid]

                                X = (xs - self.intrinsics['cx']) * zs / self.intrinsics['fx']
                                Y = (ys - self.intrinsics['cy']) * zs / self.intrinsics['fy']
                                Z = zs

                                centroid = np.array([X.mean(), Y.mean(), Z.mean()])

                                # Pubblica centroid come PointStamped
                                centroid_msg = PointStamped()
                                centroid_msg.header = rgb_msg.header
                                centroid_msg.point.x = float(centroid[0])
                                centroid_msg.point.y = float(centroid[1])
                                centroid_msg.point.z = float(centroid[2])
                                self.pub_centroid.publish(centroid_msg)

                                # Pubblica pose
                                pose = PoseStamped()
                                pose.header = rgb_msg.header
                                pose.pose.position.x = centroid[0]
                                pose.pose.position.y = centroid[1]
                                pose.pose.position.z = centroid[2]
                                pose.pose.orientation.w = 1.0
                                self.pub_pose.publish(pose)

                                rospy.loginfo(f"[YOLO Detector] {label} centroid 3D: {centroid}")

                        # Disegna contorni
                        contours, _ = cv2.findContours((mask * 255).astype(np.uint8),
                                                       cv2.RETR_EXTERNAL,
                                                       cv2.CHAIN_APPROX_SIMPLE)
                        cv2.drawContours(annotated, contours, -1, (0, 0, 255), 2)

                    # Disegna bounding box
                    cv2.rectangle(annotated, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                    cv2.putText(annotated, f"{label} {score:.2f}",
                                (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX,
                                0.6, (0, 255, 0), 2)

            # Pubblica Detection2DArray
            self.pub_detections.publish(det_array)

            # Debug
            if self.show_window:
                cv2.imshow("YOLO Detections + Segmentation", annotated)
                cv2.waitKey(1)

        except Exception as e:
            rospy.logerr(f"[YOLO Detector] Error during YOLO inference: {e}")


if __name__ == "__main__":
    rospy.init_node("yolo_detector")
    node = YoloDetectorNode()
    rospy.loginfo("[YOLO Detector] Node started, waiting for images...")
    rospy.spin()
    cv2.destroyAllWindows()
