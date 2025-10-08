#!/usr/bin/env python3
import smach
import rospy
import actionlib
from control_msgs.msg import PointHeadAction, PointHeadGoal

class SearchHand(smach.State):
    def __init__(self):
        # Ora riceve sia il punto che il frame da SMACH
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['target_point', 'target_frame'])

        self.client = actionlib.SimpleActionClient('/head_controller/point_head_action', PointHeadAction)
        rospy.loginfo("Waiting for /head_controller/point_head_action server...")
        self.client.wait_for_server()
        rospy.loginfo("Connected to head action server.")

    def execute(self, userdata):
        point = userdata.target_point
        frame = userdata.target_frame

        rospy.loginfo(f"Moving head to look at operator, coordinates {point} in frame '{frame}'")

        goal = PointHeadGoal()
        goal.target.header.frame_id = frame  # <- frame personalizzato!
        goal.target.point.x = point[0]
        goal.target.point.y = point[1]
        goal.target.point.z = point[2]

        goal.pointing_axis.x = 0.0
        goal.pointing_axis.y = 0.0
        goal.pointing_axis.z = 1.0

        # Imposta asse e durata
        goal.pointing_frame = "xtion_optical_frame"
        goal.min_duration = rospy.Duration(1.0)

        # Invia goal
        self.client.send_goal_and_wait(goal)

        state = self.client.get_state()
        if state == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo("Head movement succeeded.")
            return 'succeeded'
        else:
            rospy.logwarn("Head movement failed.")
            return 'aborted'
