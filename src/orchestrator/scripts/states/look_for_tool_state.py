#!/usr/bin/env python3
import smach
import rospy
import actionlib
from control_msgs.msg import PointHeadAction, PointHeadGoal
from sensor_msgs.msg import Image
from geometry_msgs.msg import PoseStamped, PointStamped
import threading

class LookForTools(smach.State):
    def __init__(self, scene):
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['target_point_right', 'target_point_left', 'target_frame'])

        self.client = actionlib.SimpleActionClient('/head_controller/point_head_action', PointHeadAction)
        rospy.loginfo("Waiting for /head_controller/point_head_action server...")
        self.client.wait_for_server()
        rospy.loginfo("Connected to head action server.")

        self.scene = scene

        self.object_list = ['screwdriver', 'hammer', 'wrench', 'plier'] # GET FROM ROSPARAMETERS LATER

        # params
        self.mask_topic = rospy.get_param("~mask_topic", "/grasp/mask")
        self.depth_topic = rospy.get_param("~depth_topic", "/xtion/depth_registered/image_raw")
        self.centroid_topic = rospy.get_param("~centroid_topic", "/grasp/centroid")

        self.lock = threading.Lock()

        # subscription to object detection node topic
        # subscribers (just store last messages; do not compute)
        rospy.Subscriber(self.mask_topic, Image, self.mask_cb, queue_size=1)
        rospy.Subscriber(self.depth_topic, Image, self.depth_cb, queue_size=1)
        rospy.Subscriber(self.centroid_topic, PointStamped, self.centroid_cb, queue_size=1)
        rospy.loginfo("Connected to object detection node.")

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

    def execute(self, userdata):

        point_right = userdata.target_point_right
        point_left = userdata.target_point_left
        frame = userdata.target_frame

        rospy.loginfo(f"Moving head to search for tools")

        # save starting time
        starting_time = rospy.Time.now()
        # set timeout value
        timeout_look_for_tool = rospy.Duration(30.0) # 30 sec

        while 1:# all 4 objects have not been found :
        
            if (rospy.Time.now() - starting_time) > timeout_look_for_tool :
                rospy.logwarn("Timeout expired.")
                return 'aborted'
            
            rospy.loginfo(f"Moving head to right")

            goal = PointHeadGoal()
            goal.target.header.frame_id = frame  # <- frame personalizzato!
            goal.target.point.x = point_right[0]
            goal.target.point.y = point_right[1]
            goal.target.point.z = point_right[2]

            goal.pointing_axis.x = 0.0
            goal.pointing_axis.y = 0.0
            goal.pointing_axis.z = 1.0

            goal.max_velocity = 0.3  # <-- controlla la velocità di movimento (rad/s)

            # Imposta asse e durata
            goal.pointing_frame = "xtion_optical_frame"
            goal.min_duration = rospy.Duration(1.0)

            # Invia goal
            self.client.send_goal(goal)
            self.client.wait_for_result(rospy.Duration(1.0))  # Attende che il goal sia accettato

            # Attesa extra per completare il movimento
            move_duration = 6.0  # secondi fissi o calcolati dinamicamente
            rospy.sleep(move_duration)

            rospy.loginfo(f"Moving head to left")

            goal = PointHeadGoal()
            goal.target.header.frame_id = frame  # <- frame personalizzato!
            goal.target.point.x = point_left[0]
            goal.target.point.y = point_left[1]
            goal.target.point.z = point_left[2]

            goal.pointing_axis.x = 0.0
            goal.pointing_axis.y = 0.0
            goal.pointing_axis.z = 1.0

            goal.max_velocity = 0.3  # <-- controlla la velocità di movimento (rad/s)

            # Imposta asse e durata
            goal.pointing_frame = "xtion_optical_frame"
            goal.min_duration = rospy.Duration(1.0)

            # Invia goal
            self.client.send_goal(goal)
            self.client.wait_for_result(rospy.Duration(1.0))  # Attende che il goal sia accettato

            # Attesa extra per completare il movimento
            move_duration = 6.0  # secondi fissi o calcolati dinamicamente
            rospy.sleep(move_duration)


        # save all objects centroid (with label) in rosparameters

        rospy.loginfo("All tools found.")
        return 'succeeded'

