#!/usr/bin/env python3
import rospy
import smach
from sensor_msgs.msg import JointState

class CloseGripper(smach.State):
    def __init__(self, gripper_group):
        smach.State.__init__(self,
                             outcomes=['take_tool', 'from_hand', 'aborted'],
                             input_keys=['command_type'])

        self.gripper = gripper_group
        self.joint_positions = {}
        rospy.Subscriber("/joint_states", JointState, self.joint_state_callback)
    
    def joint_state_callback(self, msg):

        for name, pos in zip(msg.name, msg.position):
            if 'gripper' in name:
                self.joint_positions[name] = pos

    def execute(self, userdata):
        # Send close command but don't wait
        self.gripper.set_joint_value_target([0.001, 0.001])
        self.gripper.go(wait=False)

        rospy.loginfo("Closing gripper and monitoring position...")


        # Return state based on command type
        branch = userdata.command_type
        if branch == 'tool':
            return 'take_tool'
        elif branch == 'hand':
            return 'from_hand'
        else:
            rospy.logerr("CloseGripper state called from unknown branch!")
            return 'aborted'
        
        # this code has to be implemented in a passive node or in a thread that can be stopped when opening the gripper

        rate = rospy.Rate(20)  # 20 Hz
        timeout = rospy.Time.now() + rospy.Duration(5)  # safety timeout
        closed_count = 0  # counter to detect object drop

        while not rospy.is_shutdown() and rospy.Time.now() < timeout:
            left = self.joint_positions.get('gripper_left_finger_joint', None)
            right = self.joint_positions.get('gripper_right_finger_joint', None)

            if left is None or right is None:
                rate.sleep()
                continue

            avg_pos = (left + right) / 2.0
            rospy.loginfo_throttle(1.0, f"Gripper avg pos: {avg_pos:.3f}")

            # Thresholds
            fully_closed_threshold = 0.005   # fully closed, probably no object
            grasped_threshold = 0.02          # closed with object

            if avg_pos <= fully_closed_threshold:
                closed_count += 1
            else:
                closed_count = 0  # resistance: object present

            # If gripper stays fully closed for several cycles → object likely dropped
            if closed_count >= 3:  # ~0.15s at 20Hz
                rospy.logwarn("⚠️ Object likely dropped!")
                return 'object_dropped'

            # If gripper stops with object inside
            if avg_pos <= grasped_threshold and avg_pos > fully_closed_threshold:
                rospy.loginfo("Gripper successfully closed on object.")
                break

            rate.sleep()

        # Return state based on command type
        branch = userdata.command_type
        if branch == 'tool':
            return 'take_tool'
        elif branch == 'hand':
            return 'from_hand'
        else:
            rospy.logerr("CloseGripper state called from unknown branch!")
            return 'aborted'