#!/usr/bin/env python3
import rospy
import smach
import yaml
from geometry_msgs.msg import PoseStamped
from tf.transformations import quaternion_from_matrix
import numpy as np
import math

class MoveToHand(smach.State):

    def __init__(self, arm_group):
        smach.State.__init__(self,
                             outcomes=['take_tool', 'from_hand', 'aborted'],
                             input_keys=['command_type','target_id'])

        self.arm = arm_group
        self.data = None
        self.path = rospy.get_param("/map_file")
        

        
        
        rospy.loginfo("Connected to service to get hand position.")
        rospy.loginfo("MoveToHand state initialized. Using MoveIt to move arm.")

    def __quaternion_from_normal(self,normal):
       
        normal = np.array(normal) / np.linalg.norm(normal)
        z_axis = normal

        # scegli un vettore di riferimento (up) per costruire una base ortogonale
        up = np.array([0, 0, 1]) if abs(z_axis[2]) < 0.99 else np.array([1, 0, 0])
        x_axis = np.cross(up, z_axis)
        x_axis /= np.linalg.norm(x_axis)
        y_axis = np.cross(z_axis, x_axis)

        R = np.eye(4)
        R[:3, 0] = x_axis
        R[:3, 1] = y_axis
        R[:3, 2] = z_axis

        return quaternion_from_matrix(R)

    def execute(self, userdata):
         
        try:
            with open(self.path, "r") as f:
                self.data= yaml.safe_load(f)
        except Exception as e:
            rospy.logwarn(f"Error to get palm data from map: {e}")
            
            
            
        # retrieve hand position by calling service
        print("PORCODDIIIIIOOOOOOOOOOOOOOOOOOO",userdata.target_id,type(userdata.target_id))
        palm = {}
        while(not palm):
            palm = self.data["landmarks"][userdata.target_id]
            
        print("PORCODDIIIIIOOOOOOOOOOOOOOOOOOO222222",palm, type(palm))
        pos_palm = palm["pos_center"]
        
        norm_palm = palm["pos_norm"]
        
        target_pose = PoseStamped()
        normal_vec = [norm_palm["x"], norm_palm["y"], norm_palm["z"]]
        try:
            # calcolo il quaternione
            qx, qy, qz, qw = self.__quaternion_from_normal(normal_vec)
            
            # build pose msg
            target_pose.header.frame_id = "base_footprint" 
            target_pose.pose.position.x = pos_palm["x"] # from service
            target_pose.pose.position.y = pos_palm["y"] # from service
            target_pose.pose.position.z = pos_palm["z"] # from service
            target_pose.pose.orientation.x = qx # ros param get
            target_pose.pose.orientation.y = qy # ros param get
            target_pose.pose.orientation.z = qz # ros param get
            target_pose.pose.orientation.w = qw # ros param get
        except Exception as e:
            rospy.logerr(f"Unexpected Error: MoveToHand {e}")
            return 'aborted'
        
        rospy.loginfo("Moving to hand pose...")

        try:
            # Imposta la posa target
            self.arm.set_pose_target(target_pose)


            # Esegui
            result = self.arm.go(wait=True)
            self.arm.stop()
            self.arm.clear_pose_targets()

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
