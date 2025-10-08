#!/usr/bin/env python3
import smach
import rospy
import numpy as np
from geometry_msgs.msg import PoseStamped, Quaternion
from perception_pkg.srv import GetTablePlane
from tf.transformations import quaternion_from_matrix
import moveit_commander

class FindTable(smach.State):

    def __init__(self, scene):

        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'])

        self.scene = scene

        # wait for the service
        rospy.loginfo("Waiting for 'get_table_plane' service...")
        rospy.wait_for_service('/get_table_plane')
        self.get_table_plane = rospy.ServiceProxy('/get_table_plane', GetTablePlane)
        rospy.loginfo("Connected to table plane detection service.")

    def execute(self, userdata):
        rospy.loginfo("Executing FindTable state...")

        try:
            # --- 1. Call service to detect table plane
            resp = self.get_table_plane()

            if resp is None:
                rospy.logwarn("Empty response from get_table_plane service.")
                return 'aborted'

            n = np.array([resp.normal.x, resp.normal.y, resp.normal.z])
            d = resp.d
            centroid = np.array([resp.table_center.x, resp.table_center.y, resp.table_center.z])

            rospy.loginfo(f"Table plane received:\n  normal={n}\n  d={d:.3f}\n  centroid={centroid}")

            # --- 2. Compute orientation from plane normal
            # Z-axis (of the table frame) aligns with plane normal
            z_axis = n / np.linalg.norm(n)
            # pick arbitrary X-axis not parallel to Z
            x_temp = np.array([1, 0, 0]) if abs(z_axis[0]) < 0.9 else np.array([0, 1, 0])
            y_axis = np.cross(z_axis, x_temp)
            y_axis /= np.linalg.norm(y_axis)
            x_axis = np.cross(y_axis, z_axis)
            x_axis /= np.linalg.norm(x_axis)

            # rotation matrix
            R = np.column_stack((x_axis, y_axis, z_axis))
            quat = quaternion_from_matrix(np.vstack((np.column_stack((R, [0, 0, 0])), [0, 0, 0, 1])))

            # --- 3. Build PoseStamped for the table
            table_pose = PoseStamped()
            table_pose.header.frame_id = "base_footprint"
            table_pose.header.stamp = rospy.Time.now()
            table_pose.pose.position.x = centroid[0]
            table_pose.pose.position.y = centroid[1]
            table_pose.pose.position.z = centroid[2]
            table_pose.pose.orientation.x = quat[0]
            table_pose.pose.orientation.y = quat[1]
            table_pose.pose.orientation.z = quat[2]
            table_pose.pose.orientation.w = quat[3]

            # --- 4. Add table as obstacle in MoveIt scene
            table_size = (1, 2, 0.02)  # RETRIEVE FROM ROSPARAMS IF POSSIBLE
            rospy.loginfo("Adding table obstacle to MoveIt scene...")
            self.scene.add_box("table", table_pose, size=table_size)
            rospy.sleep(1.0)  # wait for planning scene update

            # --- 5. Verify that the table is in the scene
            if "table" in self.scene.get_known_object_names():
                rospy.loginfo("Table successfully added as obstacle.")
                return 'succeeded'
            else:
                rospy.logwarn("Failed to add table to MoveIt scene.")
                return 'aborted'

        except rospy.ServiceException as e:
            rospy.logerr(f"Service call to get_table_plane failed: {e}")
            return 'aborted'
        except Exception as e:
            rospy.logerr(f"Unexpected error in FindTable: {e}")
            return 'aborted'