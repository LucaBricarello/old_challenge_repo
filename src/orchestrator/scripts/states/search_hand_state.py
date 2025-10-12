#!/usr/bin/env python3
import yaml
import smach
import rospy
import math
import actionlib
from control_msgs.msg import PointHeadAction, PointHeadGoal
from geometry_msgs.msg import Point

class SearchHand(smach.State):
    def __init__(self):
        # Ora riceve sia il punto che il frame da SMACH
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['target_id', 'target_frame'])

        self.client = actionlib.SimpleActionClient('/head_controller/point_head_action', PointHeadAction)
        rospy.loginfo("Waiting for /head_controller/point_head_action server...")
        self.client.wait_for_server()
        rospy.loginfo("Connected to head action server.")
        
        self.path = rospy.get_param("/map_file")

    def execute(self, userdata):
                
        # Imposta asse e durata
        goal = PointHeadGoal()
        goal.pointing_frame = "xtion_optical_frame"
        goal.target.header.frame_id = userdata.target_frame  # <- frame personalizzato!
        goal.pointing_axis.x = 0.0
        goal.pointing_axis.y = 0.0
        goal.pointing_axis.z = 1.0
        goal.min_duration = rospy.Duration(1.0)
        goal.target.point.x = 0.707  # sqrt(2)/2
        goal.target.point.y = 0.707  # sqrt(2)/2
        goal.target.point.z = 1      # punto davanti alla testa del robot (?)
            
        flag_right= 0
        flag_left= 0
        rospy.Rate(2.0) # 2 Hz --> 0.5 sec, doesn't make sense be faster than landmark_object_map node
        timer = rospy.Time.now()
        while (flag_right < 2 and flag_left < 2) and ((rospy.Time.now() - timer) < rospy.Duration(20.0)):
            # Read the data from the yaml file
            try:
                with open(self.path, "r") as f:
                    self.data = yaml.load_all(f)
            except:
                break
            
            rospy.loginfo(f"Moving head to look at operator, coordinates {goal.target.point} in frame '{goal.target.header.frame_id}'")

            # Invia goal
            self.client.send_goal(goal)
            
            while not (self.client.get_state() == actionlib.GoalStatus.SUCCEEDED) and (flag_right < 2 and flag_left < 2):
                flag_left = flag_left + 1
                flag_left = flag_left + 1
                if "LEFT_PALM" not in self.data["landmarks"] or "RIGHT_SHOULDER" in self.data["landmarks"]:
                    flag_left = 0
                if "RIGHT_PALM" not in self.data["landmarks"] and "LEFT_SHOULDER" not in self.data["landmarks"]:
                    flag_right = 0
            
            y = goal.target.point.y * -1.0
            
            goal.target.point: Point = Point()
            goal.target.point.x = 0.707
            goal.target.point.y = y
            goal.target.point.z = 1.0
            
            rospy.sleep()
            
        if flag_right < 2 and flag_left < 2:
            rospy.loginfo("Hand not found.")
            # TODO We have to decide what to do in case of failure...
            return 'aborted'
        
        if (flag_right >= 2):
            if (flag_left >= 2):
                choise = (
                        math.sqrt(
                        self.data["landmarks"]["LEFT_PALM"]["pos_center"]["x"]**2 + 
                        self.data["landmarks"]["LEFT_PALM"]["pos_center"]["y"]**2 + 
                        self.data["landmarks"]["LEFT_PALM"]["pos_center"]["z"]**2
                        ) - math.sqrt(
                            self.data["landmarks"]["RIGHT_PALM"]["pos_center"]["x"]**2 + 
                            self.data["landmarks"]["RIGHT_PALM"]["pos_center"]["y"]**2 + 
                            self.data["landmarks"]["RIGHT_PALM"]["pos_center"]["z"]**2
                        )
                    )
                
                if choise >= 0:
                    userdata.target_id = "LEFT_PALM"
                    rospy.loginfo("Left hand found.")
                    return 'succeeded'
                
            userdata.target_id = "RIGHT_PALM"
            rospy.loginfo("Right hand found.")
            return 'succeeded'
        
        userdata.target_id = "LEFT_PALM"
        rospy.loginfo("Left hand found.")
        return 'succeeded'