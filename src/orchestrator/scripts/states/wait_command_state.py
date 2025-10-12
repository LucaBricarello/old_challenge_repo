#!/usr/bin/env python3
import smach
import rospy

class WaitCommand(smach.State):
    def __init__(self):
        smach.State.__init__(self,
                             outcomes=['take_tool', 'from_hand', 'aborted', 'close'],
                             output_keys=['tool_type', 'color', 'command_type'])

        rospy.loginfo("WaitCommand state initialized.")

    def execute(self, userdata):
        rospy.loginfo("Insert command:")

        # Legge il comando da terminale
        command = input("Command (take_tool/from_hand/turn_off): ").strip()

        if command == 'take_tool':
            # Legge il nome dello strumento
            tool_name = input("Which tool to pick? ").strip()

            # Controlla che sia un tool valido
            valid_tools = ['Screwdriver', 'wrench', 'torch', 'pliers']

            if tool_name not in valid_tools:
                rospy.logwarn(f"Invalid tool '{tool_name}'. Valid options are: {valid_tools}")
                userdata.tool_type = None
                userdata.color = None
                return 'aborted'

            rospy.loginfo(f"Selected tool: {tool_name}")
            userdata.tool_type = tool_name
            userdata.color = None
            userdata.command_type = 'tool'
            return 'take_tool'

        elif command == 'from_hand':
            # Legge il nome dello strumento
            selected_color = input("Where to place the tool? (color)").strip()

            # Controlla che sia un tool valido
            valid_Colors = ['Red', 'Blue', 'Green', 'Yellow']

            if selected_color not in valid_Colors:
                rospy.logwarn(f"Invalid color '{selected_color}'. Valid colors are: {valid_Colors}")
                userdata.color = None
                userdata.tool_type = None
                return 'aborted'

            rospy.loginfo(f"Command: take tool from hand. Color: '{selected_color}'.")
            userdata.tool_type = None
            userdata.color = selected_color
            userdata.command_type = 'hand'
            return 'from_hand'
        
        elif command == 'turn_off':
            rospy.loginfo("Command: turn_off.")
            userdata.tool_type = None
            userdata.color = None
            return 'close'

        else:
            rospy.logwarn("Invalid command. Aborting.")
            userdata.tool_type = None
            userdata.color = None
            return 'aborted'
