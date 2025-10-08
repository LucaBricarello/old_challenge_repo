#!/usr/bin/env python3
import rospy
import smach

class OpenGripper(smach.State):
    def __init__(self, gripper_group):
        smach.State.__init__(self,
                             outcomes=['take_tool', 'from_hand', 'aborted'],
                             input_keys=['command_type'])

        self.gripper = gripper_group

    def execute(self, userdata):

        # Send close command and wait for command to end
        self.gripper.set_joint_value_target([0.04, 0.04])
        self.gripper.go(wait=True)

        rospy.loginfo("Opening gripper and monitoring position...")
        rospy.sleep(0.2)

        branch = userdata.command_type

        # DUMMY ENDING - FOR DEBUGGING PURPOSES

        if branch == 'tool':
            return 'take_tool'
        
        elif branch == 'hand':
            return 'from_hand'
        
        else:
            rospy.logerr("openGripper state called from branch!")
            return 'aborted'


        # STOP CHECKING FOR JOINT POSITION (DISABLE DROP TOOL PROCEDURE) AND THEN RETURN



        return 'aborted'



