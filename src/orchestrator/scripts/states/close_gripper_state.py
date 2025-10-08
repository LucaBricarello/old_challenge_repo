#!/usr/bin/env python3
import rospy
import smach
from sensor_msgs.msg import JointState

class CloseGripper(smach.State):
    def __init__(self, gripper_group):
        smach.State.__init__(self,
                             outcomes=['take_tool', 'from_hand', 'aborted'],
                             input_keys=['previous_state_in'])

        self.gripper = gripper_group
        self.joint_positions = {}
        rospy.Subscriber("/joint_states", JointState, self.joint_state_callback)
    
    def joint_state_callback(self, msg):

        for name, pos in zip(msg.name, msg.position):
            if 'gripper' in name:
                self.joint_positions[name] = pos

    def execute(self, userdata):

        branch = userdata.command_type

        # Send close command but don't wait
        self.gripper.set_joint_value_target([0.0, 0.0])
        self.gripper.go(wait=False)

        rospy.loginfo("Closing gripper and monitoring position...")
        rospy.sleep(0.2)



        # DUMMY ENDING - FOR DEBUGGING PURPOSES

        if branch == 'tool':
            return 'take_tool'
        
        elif branch == 'hand':
            return 'from_hand'
        
        else:
            rospy.logerr("CloseGripper state called from unknown previous state!")
            return 'aborted'


        # maybe run the following code with a thread (NON MI PIACE MOLTO PERCHé POI BISOGNA STOPPARE IL THREAD QUANDO PARTE LA OPEING GRIPPER PROCEDURE) and return here so the state machine can continue working


        return 'aborted'






        while not rospy.is_shutdown():
            left = self.joint_positions.get('gripper_left_finger_joint', None)
            right = self.joint_positions.get('gripper_right_finger_joint', None)
            if left is None or right is None:
                continue

            avg_pos = (left + right) / 2.0
            rospy.loginfo_throttle(1.0, f"Gripper avg pos: {avg_pos:.3f}")

            # Example thresholds (tune for your robot)
            if avg_pos > 0.02:
                # Gripper still open — object inside or moving
                pass
            elif avg_pos <= 0.005:
                # Fully closed => likely nothing grasped
                rospy.logwarn("⚠️ Gripper fully closed: object likely dropped!")
                break

            rospy.sleep(0.05)  # 20 Hz monitoring
