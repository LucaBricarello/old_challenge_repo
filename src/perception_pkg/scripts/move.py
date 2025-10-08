#!/usr/bin/env python3
import rospy
import moveit_commander
from perception_pkg.srv import GetGraspPose, GetTablePlane
from moveit_commander.exception import MoveItCommanderException
from moveit_commander import PlanningSceneInterface
from shape_msgs.msg import SolidPrimitive
from geometry_msgs.msg import Pose, PoseStamped, PointStamped, Vector3Stamped, Vector3
import tf.transformations as tf_trans
import numpy as np


def main():
    rospy.init_node("move_to_grasp_client")

    # ====== CALL grasp pose service ======
    grasp_service_name = rospy.get_param("~service_name", "get_grasp_pose")
    rospy.loginfo("Waiting for service %s...", grasp_service_name)
    rospy.wait_for_service(grasp_service_name, timeout=10.0)
    get_grasp = rospy.ServiceProxy(grasp_service_name, GetGraspPose)

    rospy.loginfo("Calling grasp pose service...")
    try:
        resp = get_grasp()
    except rospy.ServiceException as e:
        rospy.logerr("Service call failed: %s", e)
        return

    if not resp.success:
        rospy.logerr("Service returned failure: %s", resp.message)
        return

    target_pose = resp.pose
    rospy.loginfo("Received grasp pose in frame %s: pos=(%.3f, %.3f, %.3f)",
                  target_pose.header.frame_id,
                  target_pose.pose.position.x,
                  target_pose.pose.position.y,
                  target_pose.pose.position.z)

    target_pose.pose.position.z = target_pose.pose.position.z + 0.2

    # ====== CALL table collision service ======
    table_service_name = "get_table_plane"
    rospy.loginfo("Waiting for service %s...", table_service_name)
    rospy.wait_for_service(table_service_name, timeout=10.0)
    get_table = rospy.ServiceProxy(table_service_name, GetTablePlane)

    rospy.loginfo("Calling table collision service...")
    try:
        table_resp = get_table()
    except rospy.ServiceException as e:
        rospy.logwarn("Table service call failed: %s", e)
        table_resp = None

    # ====== INIT MoveIt ======
    moveit_commander.roscpp_initialize([])
    arm = moveit_commander.MoveGroupCommander("arm")  # change group if needed
    arm.set_end_effector_link("gripper_grasping_frame")
    scene = PlanningSceneInterface(synchronous=True)
    print("Planning frame is:", arm.get_planning_frame())

    arm.set_goal_position_tolerance(0.02)
    arm.set_goal_orientation_tolerance(0.05)
    arm.set_planning_time(15.0)

    # ====== ADD TABLE TO SCENE ======
    if table_resp:

        table_name = "table"
        table_dims = [1, 2, 0.00001]

        # definizione box
        #box = SolidPrimitive()
        #box.type = SolidPrimitive.BOX
        #box.dimensions = table_dims  # [x, y, z]

        # computing table_pose
        table_pose = PoseStamped()
        table_pose.header.frame_id = "base_footprint"
        table_pose.header.stamp = rospy.Time.now()

        table_pose.pose.position.x = table_resp.table_center.x
        table_pose.pose.position.y = table_resp.table_center.y
        table_pose.pose.position.z = table_resp.table_center.z

        z_axis = np.array([table_resp.normal.x,
                        table_resp.normal.y,
                        table_resp.normal.z])

        # vettore arbitrario (esempio lungo X mondo)
        v = np.array([1.0, 0.0, 0.0])
        if np.abs(np.dot(v, z_axis)) > 0.9:  # quasi parallelo
            v = np.array([0.0, 1.0, 0.0])

        x_axis = v - np.dot(v, z_axis) * z_axis
        x_axis /= np.linalg.norm(x_axis)
        y_axis = np.cross(z_axis, x_axis)
        y_axis /= np.linalg.norm(y_axis)
        x_axis = np.cross(y_axis, z_axis)
        x_axis /= np.linalg.norm(x_axis)

        R = np.column_stack((x_axis, y_axis, z_axis))
        T = np.eye(4)
        T[0:3, 0:3] = R

        quat = tf_trans.quaternion_from_matrix(T)

        table_pose.pose.orientation.x = quat[0]
        table_pose.pose.orientation.y = quat[1]
        table_pose.pose.orientation.z = quat[2]
        table_pose.pose.orientation.w = quat[3]

        # aggiunta al planning scene
        scene.add_box(name=table_name, pose=table_pose, size=table_dims)
        rospy.loginfo(f"Table added to scene: size={table_dims}, pose={table_pose.pose.position}")

        rospy.sleep(1.0)  # give scene time to update

    else:
        rospy.logwarn("No table added to scene (service failed or returned nothing).")

    # ====== PLAN TO GRASP ======
    arm.set_pose_target(target_pose)

    print(target_pose)

    rospy.loginfo("Planning/executing to grasp pose...")
    success = arm.go(wait=True)
    arm.stop()
    arm.clear_pose_targets()

    if success:
        rospy.loginfo("Arm moved to grasp pose successfully")
    else:
        rospy.logwarn("Failed to reach grasp pose")

    moveit_commander.roscpp_shutdown()

if __name__ == "__main__":
    main()
