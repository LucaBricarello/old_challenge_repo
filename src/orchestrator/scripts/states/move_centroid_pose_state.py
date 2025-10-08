#!/usr/bin/env python3
import rospy
import smach

from geometry_msgs.msg import PoseStamped

class MoveCentroidPose(smach.State):

    def __init__(self, arm_group):
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['tool_type'])

        self.arm = arm_group

        rospy.loginfo("MoveCentroidPose state initialized. Using MoveIt to move arm.")

    def execute(self, userdata):

        selected_tool = userdata.tool_type


        # retrieve selected_tool centroid from ros_params (could also be a predefined pose)

        # build pose msg
        target_pose = PoseStamped()

        target_pose.header.frame_id = "base_footprint" 
        target_pose.pose.position.x = 0 # ros param get
        target_pose.pose.position.y = 0 # ros param get
        target_pose.pose.position.z = 0 # ros param get
        target_pose.pose.orientation.x = 0 # ros param get
        target_pose.pose.orientation.y = 0 # ros param get
        target_pose.pose.orientation.z = 0 # ros param get
        target_pose.pose.orientation.w = 0 # ros param get

        rospy.loginfo("Moving to tool drop pose...")

        try:

            # Imposta la posa target
            self.group.set_pose_target(target_pose)

            # Pianifica
            plan = self.group.plan()

            if not plan or len(plan.joint_trajectory.points) == 0:
                rospy.logerr("MoveCentroidPose: no plan found!")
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
            rospy.logerr(f"MoveCentroidPose failed: {e}")
            return 'aborted'
