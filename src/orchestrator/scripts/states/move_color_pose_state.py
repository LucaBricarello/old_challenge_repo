#!/usr/bin/env python3
import rospy
import smach
import numpy as np
import tf.transformations as tf_trans

from geometry_msgs.msg import PoseStamped

class MoveColorPose(smach.State):

    def __init__(self, arm_group):
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['color', 'color_map_point'])

        self.arm = arm_group

        rospy.loginfo("MoveColorPose state initialized. Using MoveIt to move arm.")

    def execute(self, userdata):

        selected_color = userdata.color
        color_map_point_data = userdata.color_map_point

        point = color_map_point_data[selected_color]['point']
        frame = color_map_point_data[selected_color]['frame'] # shoulf already be base_footprint

        # BUILDING PRE DEFINED DROPPING ORIENTATION
        z_axis = [0, 0, -1]          # gripper opening
        x_axis = [-1, 0, 0]         # approach (flip if necessary to point down)
        y_axis = np.cross(z_axis, x_axis)   # perpendicular, right-handed

        for a in (x_axis, y_axis, z_axis):
            a /= np.linalg.norm(a)
        R = np.column_stack((x_axis, y_axis, z_axis))
        T = np.eye(4)
        T[0:3, 0:3] = R
        quat = tf_trans.quaternion_from_matrix(T)  # [x,y,z,w]

        # build pose msg
        target_pose = PoseStamped()

        target_pose.header.frame_id = frame
        target_pose.pose.position.x = point[0]
        target_pose.pose.position.y = point[1]
        target_pose.pose.position.z = point[2] + 0.1 # dropping the tool 10 cm higher than the table
        target_pose.pose.orientation.x = float(quat[0])
        target_pose.pose.orientation.y = float(quat[1])
        target_pose.pose.orientation.z = float(quat[2])
        target_pose.pose.orientation.w = float(quat[3])

        rospy.loginfo("Moving to tool drop pose...")

        try:

            # Imposta la posa target
            self.group.set_pose_target(target_pose)

            # Pianifica
            plan = self.group.plan()

            if not plan or len(plan.joint_trajectory.points) == 0:
                rospy.logerr("MoveColorPose: no plan found!")
                return 'aborted'

            # Esegui
            result = self.group.go(wait=True)
            self.group.stop()
            self.group.clear_pose_targets()

            if result:
                rospy.loginfo("Reached target pose successfully.")
                return 'succeeded'
            else:
                rospy.logerr("Execution failed.")
                return 'aborted'

        except Exception as e:
            rospy.logerr(f"MoveColorPose failed: {e}")
            return 'aborted'
