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


# --- IMPORT ROS AND EXTERNAL LIBRARIES ---
import rospy
import message_filters
from sensor_msgs.msg import Image, CameraInfo
from cv_bridge import CvBridge
import cv2
import mediapipe as mp
import math
from perception_pkg.msg import HumanLandmarkPosition

class Mediapipe_TrackingNode:
    def __init__(self, rgb_topic: str, depth_topic: str, camera_info_topic: str, disp_result: str = "off"):
        # Initialize Image-Msg converter for immages
        self.bridge = CvBridge()

        # Publisher
        self.pub = rospy.Publisher("/hands_pose_tracking/image_annotated", Image, queue_size=1)
        self.landmark_pub = rospy.Publisher("/mediapipe/landmark/position",HumanLandmarkPosition, queue_size=1)

        # Subscribers with synchronization
        rgb_sub = message_filters.Subscriber(rgb_topic, Image)  # RGB
        depth_sub = message_filters.Subscriber(depth_topic, Image) # Depth
        # Set synchronization infos
        self.ts = message_filters.ApproximateTimeSynchronizer(
            [rgb_sub, depth_sub], queue_size=10, slop=0.05
        )
        self.ts.registerCallback(self.rgbd_camera_callback)
        
        # Subscriber per CameraInfo (adjustment)
        self.camera_info_sub = rospy.Subscriber(camera_info_topic, CameraInfo, self.camera_info_callback)
        self.intrinsics = None  # Initialization of fx, fy, cx, cy

        # Mediapipe holistic (pose + hands)
        self.mp_holistic = mp.solutions.holistic
        self.holistic = self.mp_holistic.Holistic(
            static_image_mode=False,
            model_complexity=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_hands = mp.solutions.hands
        self.mp_pose = mp.solutions.pose
        self.mp_draw = mp.solutions.drawing_utils

        self.disp_result = disp_result
        rospy.loginfo("[RGBDTrackingNode] Initialized. Waiting for synchronized frames...")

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

    def rgbd_camera_callback(self, rgb_msg, depth_msg):
        if self.intrinsics is None:
            rospy.logwarn("Intrinsics not yet received, skipping frame")
            return
        # Try to convert the msgs to images
        try:
            frame_rgb = self.bridge.imgmsg_to_cv2(rgb_msg, "bgr8")  # RGB
            frame_depth = self.bridge.imgmsg_to_cv2(depth_msg, desired_encoding="passthrough")  # Depth
        except Exception as e:
            rospy.logerr(f"Failed to convert ROS Images: {e}")
            return

        # Resize RGB to boost the processing
        frame_rgb_resized = cv2.resize(frame_rgb, (640, 480))
        frame_depth_resized = cv2.resize(frame_depth, (640, 480), interpolation=cv2.INTER_NEAREST)

        # Mediapipe expects RGB
        frame_rgb_mediapipe = cv2.cvtColor(frame_rgb_resized, cv2.COLOR_BGR2RGB)
        results = self.holistic.process(frame_rgb_mediapipe)

        # Set the obtained adjustment values of the camera
        h, w, _ = frame_rgb_resized.shape
        fx = self.intrinsics['fx']
        fy = self.intrinsics['fy']
        cx = self.intrinsics['cx']
        cy = self.intrinsics['cy']

        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark

            for idx, lm in enumerate(landmarks):
                x_pix = int(lm.x * w)
                y_pix = int(lm.y * h)

                # Checking immage coordinates
                if 0 <= x_pix < w and 0 <= y_pix < h:
                    z_raw = frame_depth_resized[y_pix, x_pix]

                    # Check if depth value (not zero or NaN)
                    if z_raw > 0 and not math.isnan(z_raw):
                        # Calcola coordinate reali metriche X e Y:
                        x_m = (x_pix - cx) * z_raw / fx
                        y_m = (y_pix - cy) * z_raw / fy

                        landmark_pos: HumanLandmarkPosition = HumanLandmarkPosition()
                        # Rotation matrix between the camera of the robot and the frame of the image 
                        landmark_pos.point.header.stamp = rospy.Time.now()
                        landmark_pos.point.header.frame_id = "/xtion_rgb_optical_frame"
                        landmark_pos.label_landmark = mp.solutions.pose.PoseLandmark(idx).name
                        landmark_pos.index_landmark = idx
                        landmark_pos.point.point.x_pos = z_raw
                        landmark_pos.point.point.y_pos = y_m
                        landmark_pos.point.point.z_pos = x_m
                        print(landmark_pos)
                        self.landmark_pub.publish(landmark_pos)

                        print(f"Landmark {idx}: x={x_m:.3f} m, y={y_m:.3f} m, z={z_raw:.3f} m")
                    else:
                        print(f"Landmark {idx}: depth equal zero or NaN")
                else:
                    print(f"Landmark {idx}: not detected")

        # For debug - Showing the resulting immage by the model 
        if self.disp_result == "yes":
            # Draw hand landmarks
            if results.left_hand_landmarks:
                self.mp_draw.draw_landmarks(frame_rgb_resized, results.left_hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
            if results.right_hand_landmarks:
                self.mp_draw.draw_landmarks(frame_rgb_resized, results.right_hand_landmarks, self.mp_hands.HAND_CONNECTIONS)

            # Draw pose landmarks
            if results.pose_landmarks:
                self.mp_draw.draw_landmarks(frame_rgb_resized, results.pose_landmarks, self.mp_pose.POSE_CONNECTIONS)

            # Overlay depth information at the center
            depth_center_val = frame_depth_resized[h // 2, w // 2]
            depth_m = depth_center_val / 1.0 if depth_center_val > 0 else 0.0

            cv2.putText(frame_rgb_resized, f"Depth center: {depth_m:.3f} m",
                        (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            # (Fake) draw 2D axes at the center of the image
            center = (w // 2, h // 2)
            cv2.line(frame_rgb_resized, center, (center[0] + 50, center[1]), (0, 0, 255), 2)  # X axis - red
            cv2.line(frame_rgb_resized, center, (center[0], center[1] - 50), (0, 255, 0), 2)  # Y axis - green

            # Show the frame
            cv2.imshow("Holistic RGB-D Tracking", frame_rgb_resized)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                rospy.signal_shutdown("User closed the window")


        # Pubblica frame annotato
        annotated_msg = self.bridge.cv2_to_imgmsg(frame_rgb_resized, encoding="bgr8")
        self.pub.publish(annotated_msg)


def main():
    rospy.init_node("rgbd_tracking_node")
    try:
        rgb_topic = rospy.get_param('~rgb_topic', "/xtion/rgb/image_color")
        depth_topic = rospy.get_param('~depth_topic', "/xtion/depth_registered/image_raw")
        camera_info_topic = rospy.get_param('~camera_info_topic', "/xtion/rgb/camera_info")
    except KeyError:
        rospy.logerr("Missing parameters: rgb_topic, depth_topic or camera_info_topic")
        sys.exit(1)

    disp_result = rospy.get_param('~disp_result', "off")  # "yes" or "off"
    node = Mediapipe_TrackingNode(rgb_topic, depth_topic, camera_info_topic, disp_result)
    rospy.spin()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
