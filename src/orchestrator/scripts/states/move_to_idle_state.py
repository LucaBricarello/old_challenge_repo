#!/usr/bin/env python3
import rospy
import smach

class MoveToIdle(smach.State):

    def __init__(self, arm_group):
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['target_pose'])

        self.arm = arm_group

        rospy.loginfo("MoveToIdle state initialized. Using MoveIt to move arm.")

    def execute(self, userdata):
        rospy.loginfo("Moving to idle pose...")

        try:
            # retrieve idle pose
            idle_pose = userdata.target_pose

            # Imposta la posa target
            self.group.set_pose_target(idle_pose)

            # Pianifica
            plan = self.group.plan()

            if not plan or len(plan.joint_trajectory.points) == 0:
                rospy.logerr("MoveToIdle: no plan found!")
                return 'aborted'

            # Esegui
            result = self.group.go(wait=True)
            self.group.stop()
            self.group.clear_pose_targets()

            if result:
                rospy.loginfo("Reached idle pose successfully.")
                return 'succeeded'
            else:
                rospy.logerr("Execution failed.")
                return 'aborted'

        except Exception as e:
            rospy.logerr(f"MoveToIdle failed: {e}")
            return 'aborted'
