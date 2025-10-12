#!/usr/bin/env python3
import rospy

import os
import sys

import smach
import moveit_commander
import yaml

from geometry_msgs.msg import PoseStamped
from smach_ros import IntrospectionServer

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from states.look_at_point_state import LookAtPoint
from states.find_table_state import FindTable
from states.look_for_tool_state import LookForTools
from states.wait_command_state import WaitCommand
from states.look_tool_centroid_state import LookToolCentroid
from states.search_hand_state import SearchHand
from states.close_gripper_state import CloseGripper
from states.open_gripper_state import OpenGripper
from states.move_to_idle_state import MoveToIdle
from states.move_color_pose_state import MoveColorPose
from states.move_to_hand_state import MoveToHand
from states.move_to_tool_state import MoveToTool
from states.remove_tool_from_obstacles_state import RemoveToolFromObstacles
from states.add_tool_to_obstacles_state import AddToolToObstacles

def main():

    rospy.init_node('tiago_state_machine')



    # inizializzazione unica
    moveit_commander.roscpp_initialize([])
    scene = moveit_commander.PlanningSceneInterface()
    arm = moveit_commander.MoveGroupCommander("arm_torso")
    arm.set_end_effector_link("gripper_grasping_frame")
    print("Planning frame is:", arm.get_planning_frame()) # if not base_footprint change

    arm.set_goal_position_tolerance(0.01)
    arm.set_goal_orientation_tolerance(0.02)
    arm.set_planning_time(10.0)

    gripper = moveit_commander.MoveGroupCommander("gripper")


    rospy.sleep(1.0)  # tempo per inizializzare la scena



    sm = smach.StateMachine(outcomes=['DONE', 'FAILED'])





    # CHRI
    # set this variables as rosparams
    #map_obdet_land_file_path = rospy.get_param("/my_map") 
    #try:
    #    with open(map_obdet_land_file_path, 'r') as f :
    #        yaml.safe_load(f)
    #except Exception as e:
    #    rospy.logwarn(f"Errore recupero mappa: {e}")



    # set table position before running (maybe set as rosparams)
    sm.userdata.look_frame = "base_footprint"            # referring frame

    sm.userdata.look_point = (0.0, 0.0, 0.45)        # point to look

    sm.userdata.look_point_left = (0.3, 0.3, 0.4)
    sm.userdata.look_point_right = (0.3, -0.3, 0.4)

    sm.userdata.id_position = ""


    idle_pose_def = {
        'torso_lift_joint': 0.0,
        'arm_1_joint': 0.0,
        'arm_2_joint': 0.0,
        'arm_3_joint': 0.0,
        'arm_4_joint': 0.0,
        'arm_5_joint': 0.0,
        'arm_6_joint': 0.0,
        'arm_7_joint': 0.0,
    }

    sm.userdata.idle_pose = idle_pose_def



    color_map_point_def = {
        'Red': {
            'point': (0.0, 0.0, 0.0),
            'frame': "base_footprint"
        },
        'Blue': {
            'point': (0.0, 0.0, 0.0),
            'frame': "base_footprint"
        },
        'Green': {
            'point': (0.0, 0.0, 0.0),
            'frame': "base_footprint"
        },
        'Yellow': {
            'point': (0.0, 0.0, 0.0),
            'frame': "base_footprint"
        },
    }

    sm.userdata.color_map_point_detected = color_map_point_def


    # To retrive value
    #color_map_point_def['Red']['point']   # -> (0.0, 0.0, 0.0)
    #color_map_point_def['Red']['frame']   # -> "base_footprint"









    with sm:

        # DONE (READY FOR TESTING)
        # moves head to look at table position
        smach.StateMachine.add('LOOK_AT_POINT',
                               LookAtPoint(),
                               transitions={'succeeded':'FIND_TABLE',
                                            'aborted':'FAILED'},
                               remapping={'target_point':'look_point',
                                          'target_frame':'look_frame'})
        
        # DONE (READY FOR TESTING)
        # retrieves table plane equation, adds table as obstacle
        smach.StateMachine.add('FIND_TABLE',
                               FindTable(scene),
                               transitions={'succeeded':'LOOK_FOR_TOOLS',
                                            'aborted':'FAILED'})
        
        # (TESTABLE) (right now code adapted to the detection of only the screwdriver)
        # look left and right to search for tools, memorize centroid, add as obstacles
        smach.StateMachine.add('LOOK_FOR_TOOLS',
                               LookForTools(scene),
                               transitions={'succeeded':'WAIT_COMMAND',
                                            'aborted':'FAILED'},
                               remapping={'target_point_right':'look_point_right',
                                          'target_point_left':'look_point_left',
                                          'target_frame':'look_frame'})
        
        # DONE (READY FOR TESTING)
        # waits for operator command
        smach.StateMachine.add('WAIT_COMMAND',
                               WaitCommand(),
                               transitions={'take_tool':'LOOK_TOOL_CENTROID',
                                            'from_hand':'SEARCH_HAND',
                                            'aborted':'WAIT_COMMAND',
                                            'close':'DONE'},
                               remapping={'tool_type':'selected_tool',
                                          'color':'selected_color',
                                          'branch':'command_type'})
        
        # DONE (READY FOR TESTING)
        # retrieves memorized tool centroid position from fixed rosparams and looks at that position
        smach.StateMachine.add('LOOK_TOOL_CENTROID',
                               LookToolCentroid(),
                               transitions={'succeeded':'REMOVE_TOOL_FROM_OBSTACLES',
                                            'aborted':'FAILED'},
                               remapping={'tool_type':'selected_tool'})

        # DONE (READY FOR TESTING)
        # removes tool given in input from obstacle list
        smach.StateMachine.add('REMOVE_TOOL_FROM_OBSTACLES',
                               RemoveToolFromObstacles(scene),
                               transitions={'succeeded':'MOVE_TO_TOOL',
                                            'aborted':'FAILED'},
                               remapping={'tool_type':'selected_tool'})
        
        # LUCA
        # TO FINISH ... call service by specifying tool type in service request
        # calls grasp pose srv and moves gripper to grasp pose (could implement pre grasp pose here)
        smach.StateMachine.add('MOVE_TO_TOOL',
                               MoveToTool(arm),
                               transitions={'succeeded':'CLOSE_GRIPPER',
                                            'aborted':'FAILED'},
                               remapping={'tool_type':'selected_tool'})
        
        # TESTABLE WITH DUMMY ENDING
        # GIAN study how to control gripper joints position and enact drop tool sequence
        # TO FINISH ... add dummy ending by checking previous state
        # closes the gripper starts control on gripper joint position to eventually enact tool drop routine
        smach.StateMachine.add('CLOSE_GRIPPER',
                               CloseGripper(gripper),
                               transitions={'take_tool':'SEARCH_HAND',
                                            'from_hand':'MOVE_COLOR_POSE',
                                            'aborted':'FAILED'},
                               remapping={'branch':'command_type'})
        
        # DONE (READY FOR TESTING)
        # moves camera to look at position where operator is supposed to be (fixed at start)
        smach.StateMachine.add('SEARCH_HAND',
                               SearchHand(),
                               transitions={'succeeded':'MOVE_TO_HAND',
                                            'aborted':'FAILED'},
                               remapping={'target_id':'id_position',
                                          'target_frame':'look_frame'})
        
        # CHRI create service node that retrives hand position wrt base_footprint
        # TO FINISH ... retrieve hand position from service (OR USE DUMMY POSITION)
        # retrives hand position in space and moves gripper to that position with predefined orientation
        smach.StateMachine.add('MOVE_TO_HAND',
                               MoveToHand(arm),
                               transitions={'take_tool':'OPEN_GRIPPER',
                                            'from_hand':'CLOSE_GRIPPER',
                                            'aborted':'FAILED'},
                               remapping={'branch':'command_type',
                                          'target_id':'id_position'})
        
        # TESTABLE WITH DUMMY ENDING
        # GIAN study how to control gripper joints position and stop drop tool sequence
        # TO FINISH ... add dummy ending by checking previous state
        # opens the gripper stops control on gripper joint position to eventually enact tool drop routine
        smach.StateMachine.add('OPEN_GRIPPER',
                               OpenGripper(gripper),
                               transitions={'take_tool':'MOVE_TO_IDLE',
                                            'from_hand':'MOVE_TO_IDLE',
                                            'aborted':'FAILED'},
                               remapping={'branch':'command_type'})
        
        # CHRI
        # TO FINISH ... retrieve centroid position from rosparams
        # retrieve selected tool centroid from rosparams, move to that position with predefined orientation
        smach.StateMachine.add('MOVE_COLOR_POSE',
                               MoveColorPose(arm),
                               transitions={'succeeded':'OPEN_GRIPPER',
                                            'aborted':'FAILED'},
                               remapping={'color':'selected_color',
                                          'color_map_point':'color_map_point_detected'})

        # DONE (READY FOR TESTING) (TO_BE_REMOVED)
        # adds tool given in input to obstacle list
        #smach.StateMachine.add('ADD_TOOL_TO_OBSTACLES',
        #                       AddToolToObstacles(scene),
        #                       transitions={'succeeded':'MOVE_TO_IDLE',
        #                                    'aborted':'FAILED'},
        #                       remapping={'tool_type':'selected_tool'})

        # DONE (READY FOR TESTING)
        # moves gripper to idle pose (Idle pose defined as rosparameter)
        smach.StateMachine.add('MOVE_TO_IDLE',
                               MoveToIdle(arm),
                               transitions={'succeeded':'WAIT_COMMAND',
                                            'aborted':'FAILED'},
                               remapping={'target_joint':'idle_pose'})
    
    sis = IntrospectionServer('tiago_smach_server', sm, '/SM_ROOT')
    sis.start()
    
    outcome = sm.execute()
    rospy.loginfo(f"State machine finished with outcome: {outcome}")
    
    sis.stop()
    
if __name__ == '__main__':
    main()
