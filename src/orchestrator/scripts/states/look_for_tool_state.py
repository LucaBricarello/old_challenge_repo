#!/usr/bin/env python3
import smach
import rospy
import actionlib
from control_msgs.msg import PointHeadAction, PointHeadGoal

class LookForTools(smach.State):
    def __init__(self):
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['target_point_right', 'target_point_left', 'target_frame'])

        self.client = actionlib.SimpleActionClient('/head_controller/point_head_action', PointHeadAction)
        rospy.loginfo("Waiting for /head_controller/point_head_action server...")
        self.client.wait_for_server()
        rospy.loginfo("Connected to head action server.")

        # subscription to object detection node topic
        rospy.loginfo("Connected to head action server.")

    def obj_det_callback(self, obj_det_msg):

        # save in global variable objects identified

        return

    def execute(self, userdata):

        point_right = userdata.target_point_right
        point_left = userdata.target_point_left
        frame = userdata.target_frame

        rospy.loginfo(f"Moving head to search for tools")

        # save starting time
        # set timeout value

        while # all 4 objects have not been found :
        
            if # check for timeout :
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

            # Imposta asse e durata
            goal.pointing_frame = "xtion_optical_frame"
            goal.min_duration = rospy.Duration(1.0)

            # Invia goal
            self.client.send_goal_and_wait(goal)

            state = self.client.get_state()

            while state == # in movement :
                #wait

            rospy.loginfo(f"Moving head to left")

            goal = PointHeadGoal()
            goal.target.header.frame_id = frame  # <- frame personalizzato!
            goal.target.point.x = point_left[0]
            goal.target.point.y = point_left[1]
            goal.target.point.z = point_left[2]

            goal.pointing_axis.x = 0.0
            goal.pointing_axis.y = 0.0
            goal.pointing_axis.z = 1.0

            # Imposta asse e durata
            goal.pointing_frame = "xtion_optical_frame"
            goal.min_duration = rospy.Duration(1.0)

            # Invia goal
            self.client.send_goal_and_wait(goal)

            state = self.client.get_state()

            while state == # in movement :
                #wait


        # save all objects centroid (with label) in rosparameters

        rospy.loginfo("All tools found.")
        return 'succeeded'

