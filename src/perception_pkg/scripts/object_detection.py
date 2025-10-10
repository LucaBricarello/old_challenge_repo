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
from ultralytics import YOLO
from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PointStamped
from cv_bridge import CvBridge

# TF2
import tf2_ros
import tf2_geometry_msgs  # per far funzionare transform su PointStamped

# Custom msgs
from perception_pkg.msg import DetectedObject, DetectedObjects


last_timestamp_computation = 0.0

# Lista oggetti (TODO: spostare in ROSPARAM)
object_list = ['screwdriver', 'hammer', 'wrench', 'plier']


class YoloDetectorNode:
    def __init__(self):
        # --- Parametri ---
        model_path = rospy.get_param("~model_path", "best.pt")
        self.conf_thres = rospy.get_param("~conf_threshold", 0.5)
        self.show_window = rospy.get_param("~show_window", True)
        self.camera_info_topic = rospy.get_param("~camera_info_topic", "/xtion/rgb/camera_info")
        self.camera_frame = rospy.get_param("~camera_frame", "xtion_depth_optical_frame")
        self.target_frame = rospy.get_param("~target_frame", "base_footprint")

        rospy.loginfo(f"[YOLO Detector] Loading model {model_path} on CPU...")
        self.model = YOLO(model_path)
        self.device = "cpu"

        self.bridge = CvBridge()

        # --- Publisher unico ---
        self.pub_custom = rospy.Publisher("detected_objects", DetectedObjects, queue_size=1)

        # --- Variabili ---
        self.intrinsics = None
        self.depth_img = None

        # --- Identified tools memory ---
        self.identified_tools = {}
        rospy.set_param("/identified_tools", {})  # inizializza param globale vuoto

        # --- TF2 ---
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer)

        # --- Subscribers ---
        rospy.Subscriber("/xtion/rgb/image_raw", Image, self.image_callback, queue_size=1)
        rospy.Subscriber("/xtion/depth_registered/image_raw", Image, self.depth_callback, queue_size=1)
        self.camera_info_sub = rospy.Subscriber(self.camera_info_topic, CameraInfo, self.camera_info_callback)

    def camera_info_callback(self, msg: CameraInfo):
        if self.intrinsics is None:
            self.intrinsics = {
                'fx': msg.K[0],
                'fy': msg.K[4],
                'cx': msg.K[2],
                'cy': msg.K[5]
            }
            rospy.loginfo(f"[YOLO Detector] Camera intrinsics received: {self.intrinsics}")
            self.camera_info_sub.unregister()

    def depth_callback(self, msg):
        try:
            self.depth_img = self.bridge.imgmsg_to_cv2(msg, desired_encoding="passthrough")
        except Exception as e:
            rospy.logwarn(f"[YOLO Detector] Depth conversion error: {e}")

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
        rospy.loginfo(f"[YOLO Detector] Processing frame at {actual_timestamp:.2f}s")

        try:
            cv_img = self.bridge.imgmsg_to_cv2(rgb_msg, desired_encoding="bgr8")

            # --- YOLO inference ---
            results = self.model.predict(
                source=cv_img,
                device=self.device,
                conf=self.conf_thres,
                imgsz=640,
                verbose=False,
            )

            #rospy.loginfo(results)

            annotated = cv_img.copy()
            detected_objects_msg = DetectedObjects()
            detected_objects_msg.header = rgb_msg.header

            for r in results:
                for i, box in enumerate(r.boxes):
                    cls_id = int(box.cls)
                    score = float(box.conf)
                    label = self.model.names[cls_id]

                    #if label not in object_list:
                    #    continue

                    obj_msg = DetectedObject()
                    obj_msg.label = label
                    obj_msg.confidence = score
                    obj_msg.index_cls = cls_id

                    if r.masks is not None:
                        mask = (r.masks.data[i].cpu().numpy() > 0.5).astype(np.uint8)

                        # Maschera -> Image
                        mask_msg = self.bridge.cv2_to_imgmsg(mask * 255, encoding="mono8")
                        mask_msg.header = rgb_msg.header
                        obj_msg.mask = mask_msg

                        # Calcolo centroid dal depth
                        ys, xs = np.where(mask > 0)
                        if len(xs) > 0:
                            zs = self.depth_img[ys, xs]
                            valid = zs > 0
                            if np.any(valid):
                                xs = xs[valid]
                                ys = ys[valid]
                                zs = zs[valid]

                                X = (xs - self.intrinsics['cx']) * zs / self.intrinsics['fx']
                                Y = (ys - self.intrinsics['cy']) * zs / self.intrinsics['fy']
                                Z = zs
                                centroid = np.array([X.mean(), Y.mean(), Z.mean()])

                                # --- Trasforma in base_footprint ---
                                centroid_cam = PointStamped()
                                centroid_cam.header.frame_id = self.camera_frame
                                centroid_cam.header.stamp = rgb_msg.header.stamp
                                centroid_cam.point.x = float(centroid[0])
                                centroid_cam.point.y = float(centroid[1])
                                centroid_cam.point.z = float(centroid[2])

                                try:
                                    centroid_base = self.tf_buffer.transform(
                                        centroid_cam, 
                                        self.target_frame,
                                        timeout=rospy.Duration(0.5)
                                    )
                                    obj_msg.position = centroid_base
                                    rospy.loginfo(f"[YOLO Detector] {label} centroid base: "
                                                  f"({centroid_base.point.x:.3f}, "
                                                  f"{centroid_base.point.y:.3f}, "
                                                  f"{centroid_base.point.z:.3f})")
                                    
                                    # --- Salva nei ROS param solo se non già presente ---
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
                                        rospy.loginfo(f"[YOLO Detector] NEW tool added to param server: {label} -> {self.identified_tools[label]}")


                                except Exception as e:
                                    rospy.logwarn(f"[YOLO Detector] TF transform failed: {e}")

                        # Disegna contorni
                        contours, _ = cv2.findContours((mask * 255).astype(np.uint8),
                                                       cv2.RETR_EXTERNAL,
                                                       cv2.CHAIN_APPROX_SIMPLE)
                        cv2.drawContours(annotated, contours, -1, (0, 0, 255), 2)

                    # Disegna bounding box
                    xyxy = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = xyxy
                    cv2.rectangle(annotated, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                    cv2.putText(annotated, f"{label} {score:.2f}",
                                (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX,
                                0.6, (0, 255, 0), 2)

                    detected_objects_msg.objects.append(obj_msg)

            self.pub_custom.publish(detected_objects_msg)

            if self.show_window:
                try:
                    cv2.imshow("YOLO Detections + Segmentation", annotated)
                    cv2.waitKey(1)
                except cv2.error:
                    pass

        except Exception as e:
            rospy.logerr(f"[YOLO Detector] Error during inference: {e}")


if __name__ == "__main__":
    rospy.init_node("yolo_detector")
    node = YoloDetectorNode()
    rospy.loginfo("[YOLO Detector] Node started, waiting for images...")
    rospy.spin()
    cv2.destroyAllWindows()