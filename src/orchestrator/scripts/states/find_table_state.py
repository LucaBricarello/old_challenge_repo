#!/usr/bin/env python3
import smach
import rospy

class FindTable(smach.State):
    def __init__(self):
        smach.State.__init__(self,
                             outcomes=['succeeded', 'aborted'])
        
        # add service node subscription

        rospy.loginfo("Connected to table find node service.")

        # add service node subscription

        rospy.loginfo("Connected to add/remove obstacle node service.")

    def execute(self, userdata):

        # call service find table plane equation

        # save service response

        # call service to add table as obstacle

        # save service response

        if # response says success :
            rospy.loginfo("Table detected and added as an obstacle.")
            return 'succeeded'
        else:
            rospy.logwarn("Table detection failed.")
            return 'aborted'
