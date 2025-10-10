#!/usr/bin/env python3
import rospy
import smach
from lib.obstacle_lib import AddSphereObstacle
from geometry_msgs.msg import PoseStamped

class AddToolToObstacles(smach.State):
    def __init__(self, scene):
        smach.State.__init__(self, outcomes=['succeeded', 'aborted'],
                             input_keys=['tool_type'])
        self.scene = scene
        rospy.loginfo("AddToolToObstacles state initialized.")

    def execute(self, userdata):
        selected_tool = userdata.tool_type

        if not selected_tool:
            rospy.logerr("No tool_type provided to AddToolToObstacles.")
            return 'aborted'

        # Read centroid from parameter server
        param_path = f"/identified_tools/{selected_tool}/position"
        if not rospy.has_param(param_path):
            rospy.logerr(f"Parameter {param_path} not found!")
            return 'aborted'

        centroid = rospy.get_param(param_path)
        if len(centroid) != 3:
            rospy.logerr(f"Invalid centroid for {selected_tool}: {centroid}")
            return 'aborted'
        
        param_path_frame = f"/identified_tools/{selected_tool}/frame_id"
        frame_id = centroid = rospy.get_param(param_path_frame)

        obstacle_radius = 0.05

        outcome = AddSphereObstacle(selected_tool, centroid, frame_id, obstacle_radius, self.scene)

        return outcome