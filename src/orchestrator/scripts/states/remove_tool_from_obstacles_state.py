#!/usr/bin/env python3
import rospy
import smach
import moveit_commander

class RemoveToolFromObstacles(smach.State):
    def __init__(self, scene):
        smach.State.__init__(self, outcomes=['succeeded', 'aborted'],
                             input_keys=['tool_type'])
        self.scene = scene
        rospy.loginfo("RemoveToolFromObstacles state initialized.")

    def execute(self, userdata):
        tool_name = userdata.tool_type

        if not tool_name:
            rospy.logerr("No tool_type provided to RemoveToolFromObstacles.")
            return 'aborted'

        object_name = f"obstacle_{tool_name}"

        rospy.loginfo(f"Removing {object_name} from planning scene.")

        try:
            self.scene.remove_world_object(object_name)
            rospy.sleep(1.0)  # small delay to ensure MoveIt updates

            # Verify it was removed
            if object_name not in self.scene.get_known_object_names():
                rospy.loginfo(f"{object_name} successfully removed from planning scene.")
                return 'succeeded'
            else:
                rospy.logwarn(f"{object_name} still exists after removal.")
                return 'aborted'

        except Exception as e:
            rospy.logerr(f"Failed to remove obstacle: {e}")
            return 'aborted'
