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

    def quaternion_from_normal(normal):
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

        # retrieve hand position by calling service
        palm_lx = self.data["landamrks"]["LEFT_PALM"]
        palm_rx = self.data["landamrks"]["RIGHT_PALM"]
        
        pos_palm_lx= palm_lx["pos_center"]
        pos_palm_rx= palm_rx["pos_center"]
        
        norm_palm_lx= palm_lx["pos_norm"]
        norm_palm_rx= palm_rx["pos_norm"]
        
        target_pose = PoseStamped()

        # to decide the hand to reach I suppose the human will move his hand toward the robot, making target hand closer to the robot
        # based on the command it is possible to select the hand differently
        # WAITING FOR COMMAND PART
        dist_rx = math.sqrt(palm_rx["x"]**2 +palm_rx["y"]**2+palm_rx["z"]**2)
        dist_lx = math.sqrt(palm_lx["x"]**2 +palm_lx["y"]**2+palm_lx["z"]**2)
        
        # Associare Mano da gestire
        if dist_lx < dist_rx:
            # I get left hand of human
            
            # calcolo il quaternione
            qx, qy, qz, qw = self.quaternion_from_normal(norm_palm_lx)
            
            # build pose msg

            target_pose.header.frame_id = "base_footprint" 
            target_pose.pose.position.x = pos_palm_lx["x"] # from service
            target_pose.pose.position.y = pos_palm_lx["y"] # from service
            target_pose.pose.position.z = pos_palm_lx["z"] # from service
            target_pose.pose.orientation.x = qx # ros param get
            target_pose.pose.orientation.y = qy # ros param get
            target_pose.pose.orientation.z = qz # ros param get
            target_pose.pose.orientation.w = qw # ros param get
        elif dist_lx > dist_rx:
            # I get right hand of human

            
            # calcolo il quaternione
            qx, qy, qz, qw = self.quaternion_from_normal(norm_palm_rx)
            
            # build pose msg

            target_pose.header.frame_id = "base_footprint" 
            target_pose.pose.position.x = pos_palm_rx["x"] # from service
            target_pose.pose.position.y = pos_palm_rx["y"] # from service
            target_pose.pose.position.z = pos_palm_rx["z"] # from service
            target_pose.pose.orientation.x = qx # ros param get
            target_pose.pose.orientation.y = qy # ros param get
            target_pose.pose.orientation.z = qz # ros param get
            target_pose.pose.orientation.w = qw # ros param get
        else:
            rospy.logerr("Unexpected Error: MoveToHand")
            return 'aborted'
        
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
