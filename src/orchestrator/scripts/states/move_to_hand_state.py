#!/usr/bin/env python3
import rospy
import smach
import yaml
from geometry_msgs.msg import PoseStamped

class MoveToHand(smach.State):

    def __init__(self, arm_group):
        smach.State.__init__(self,
                             outcomes=['take_tool', 'from_hand', 'aborted'],
                             input_keys=['command_type'])

        self.arm = arm_group
        self.data = None
        self.path = rospy.get_param("/map_file")
        
        try:
            with open(self.path, "r") as f:
                self.data= yaml.load_all(f)
        except Exception as e:
            rospy.logwarn(f"Error to get palm data from map: {e}")
        
        
        rospy.loginfo("Connected to service to get hand position.")
        rospy.loginfo("MoveToHand state initialized. Using MoveIt to move arm.")

    def execute(self, userdata):

        # retrieve hand position by calling service
        palm_lx = self.data["landamrks"][33]
        palm_rx = self.data["landamrks"][34]
        
        pos_palm_lx= palm_lx["pos_center"]
        pos_palm_rx= palm_rx["pos_center"]
        
        norm_palm_lx= palm_lx["pos_norm"]
        norm_palm_rx= palm_rx["pos_norm"]
        
        
        

        # build pose msg
        target_pose = PoseStamped()

        target_pose.header.frame_id = "base_footprint" 
        target_pose.pose.position.x = 0 # from service
        target_pose.pose.position.y = 0 # from service
        target_pose.pose.position.z = 0 # from service
        target_pose.pose.orientation.x = 0 # ros param get
        target_pose.pose.orientation.y = 0 # ros param get
        target_pose.pose.orientation.z = 0 # ros param get
        target_pose.pose.orientation.w = 0 # ros param get

        rospy.loginfo("Moving to hand pose...")

        try:

            # Imposta la posa target
            self.group.set_pose_target(target_pose)

            # Pianifica
            plan = self.group.plan()

            if not plan or len(plan.joint_trajectory.points) == 0:
                rospy.logerr("MoveToHand: no plan found!")
                return 'aborted'

            # Esegui
            result = self.group.go(wait=True)
            self.group.stop()
            self.group.clear_pose_targets()

            branch = userdata.command_type

            if result:
                rospy.loginfo("Reached target pose successfully.")
                if branch == 'tool':
                    return 'take_tool'
                elif branch == 'hand':
                    return 'from_hand'
                else:
                    rospy.logerr("Unexpected Error: MoveToHand")
                    return 'aborted'
            else:
                rospy.logerr("Execution failed.")
                return 'aborted'

        except Exception as e:
            rospy.logerr(f"MoveToHand failed: {e}")
            return 'aborted'
