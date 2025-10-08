#!/usr/bin/env python3
import rospy
import smach

class OpenGripper(smach.State):
    def __init__(self, gripper_group):
        smach.State.__init__(self,
                             outcomes=['take_tool', 'from_hand', 'aborted'])

        self.gripper = gripper_group

    def execute(self, userdata):

        # Send close command and wait for command to end
        self.gripper.set_joint_value_target([0.04, 0.04])
        self.gripper.go(wait=True)

        rospy.loginfo("Closing gripper and monitoring position...")
        rospy.sleep(0.2)



        # STOP CHECKING FOR JOINT POSITION (DISABLE DROP TOOL PROCEDURE) AND THEN RETURN



        return 'aborted'



