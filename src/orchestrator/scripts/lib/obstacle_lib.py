#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import PoseStamped

def AddSphereObstacle(selected_tool, centroid, frame_id, obstacle_radius, scene):

    # Create the spherical obstacle pose
    pose = PoseStamped()
    pose.header.frame_id = frame_id
    pose.pose.position.x = centroid[0]
    pose.pose.position.y = centroid[1]
    pose.pose.position.z = centroid[2]
    pose.pose.orientation.w = 1.0

    radius = obstacle_radius
    object_name = f"obstacle_{selected_tool}"

    rospy.loginfo(f"Adding {object_name} at {centroid} with radius {radius}.")

    try:
        # Add the spherical obstacle
        scene.add_sphere(object_name, pose, radius)
        rospy.sleep(1.0)  # small delay to ensure MoveIt scene updates

        # Verify it was added
        if object_name in scene.get_known_object_names():
            rospy.loginfo(f"{object_name} successfully added to planning scene.")
            return 'succeeded'
        else:
            rospy.logwarn(f"{object_name} not found after addition.")
            return 'aborted'

    except Exception as e:
        rospy.logerr(f"Failed to add obstacle: {e}")
        return 'aborted'
