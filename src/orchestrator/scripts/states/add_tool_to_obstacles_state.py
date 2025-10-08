#!/usr/bin/env python3
import rospy
import smach
import moveit_commander
from geometry_msgs.msg import PoseStamped

class AddToolToObstacles(smach.State):
    def __init__(self, scene):
        smach.State.__init__(self, outcomes=['succeeded', 'aborted'],
                             input_keys=['tool_type'])
        self.scene = scene
        rospy.loginfo("AddToolToObstacles state initialized.")

    def execute(self, userdata):
        tool_name = userdata.tool_type

        if not tool_name:
            rospy.logerr("No tool_type provided to AddToolToObstacles.")
            return 'aborted'

        # Read centroid from parameter server
        param_path = f"/tools/{tool_name}/centroid"
        if not rospy.has_param(param_path):
            rospy.logerr(f"Parameter {param_path} not found!")
            return 'aborted'

        centroid = rospy.get_param(param_path)
        if len(centroid) != 3:
            rospy.logerr(f"Invalid centroid for {tool_name}: {centroid}")
            return 'aborted'

        # Create the spherical obstacle pose
        pose = PoseStamped()
        pose.header.frame_id = "base_footprint"  # or whatever your fixed frame is
        pose.pose.position.x = centroid[0]
        pose.pose.position.y = centroid[1]
        pose.pose.position.z = centroid[2]
        pose.pose.orientation.w = 1.0

        radius = 0.05  # 5 cm
        object_name = f"obstacle_{tool_name}"

        rospy.loginfo(f"Adding {object_name} at {centroid} with radius {radius}.")

        try:
            # Add the spherical obstacle
            self.scene.add_sphere(object_name, pose, radius)
            rospy.sleep(1.0)  # small delay to ensure MoveIt scene updates

            # Verify it was added
            if object_name in self.scene.get_known_object_names():
                rospy.loginfo(f"{object_name} successfully added to planning scene.")
                return 'succeeded'
            else:
                rospy.logwarn(f"{object_name} not found after addition.")
                return 'aborted'

        except Exception as e:
            rospy.logerr(f"Failed to add obstacle: {e}")
            return 'aborted'
