#!/usr/bin/env python3
import rospy
import smach
import copy

from geometry_msgs.msg import PoseStamped
from perception_pkg.srv import GetGraspPose, GetGraspPoseRequest, GetGraspPoseResponse


class MoveToTool(smach.State):

    def __init__(self, arm_group):
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'],
                             input_keys=['tool_type'])

        self.arm = arm_group

        # wait for service
        service_name = "get_grasp_pose"
        rospy.loginfo(f"Waiting for service {service_name} ...")
        rospy.wait_for_service(service_name)
        self.grasp_srv = rospy.ServiceProxy(service_name, GetGraspPose)
        rospy.loginfo("Connected to service to get tool grasping pose.")

        rospy.loginfo("MoveToTool state initialized. Using MoveIt to move arm.")

    def execute(self, userdata):

        selected_tool = userdata.tool_type
        rospy.loginfo(f"[MoveToTool] Requesting grasp pose for tool: {selected_tool}")

        try:
            req = GetGraspPoseRequest()
            req.selected_tool = selected_tool
            resp: GetGraspPoseResponse = self.grasp_srv(req)
        except rospy.ServiceException as e:
            rospy.logerr(f"[MoveToTool] Service call failed: {e}")
            return 'aborted'

        if not resp.success:
            rospy.logerr(f"[MoveToTool] Service failed: {resp.message}")
            return 'aborted'

        target_pose: PoseStamped = resp.pose
        rospy.loginfo(f"[MoveToTool] Received grasp pose in {target_pose.header.frame_id}: "
                      f"pos=({target_pose.pose.position.x:.3f}, "
                      f"{target_pose.pose.position.y:.3f}, "
                      f"{target_pose.pose.position.z:.3f})")

        rospy.loginfo("Moving to tool grasp pose...")


        try:
            pre_target_pose = copy.deepcopy(target_pose)

            pre_target_pose.pose.position.z = pre_target_pose.pose.position.z + 0.1

            self.arm.set_pose_target(pre_target_pose)

            print(pre_target_pose)

            # Esegui
            result = self.arm.go(wait=True)
            self.arm.stop()
            self.arm.clear_pose_targets()

            if result:
                rospy.loginfo("[MoveToTool] Reached target pose successfully.")
            else:
                rospy.logerr("[MoveToTool] Execution failed.")

        except Exception as e:
            rospy.logerr(f"[MoveToTool] Exception during motion: {e}")

        try:
            # Imposta la posa target
            self.arm.set_pose_target(target_pose)

            print(target_pose)

            # Pianifica
            #plan = self.arm.plan()

            #if not plan or len(plan.joint_trajectory.points) == 0:
            #    rospy.logerr("[MoveToTool] No plan found!")
            #    return 'aborted'

            # Esegui
            result = self.arm.go(wait=True)
            self.arm.stop()
            self.arm.clear_pose_targets()

            if result:
                rospy.loginfo("[MoveToTool] Reached target pose successfully.")
                return 'succeeded'
            else:
                rospy.logerr("[MoveToTool] Execution failed.")
                return 'aborted'

        except Exception as e:
            rospy.logerr(f"[MoveToTool] Exception during motion: {e}")
            return 'aborted'
