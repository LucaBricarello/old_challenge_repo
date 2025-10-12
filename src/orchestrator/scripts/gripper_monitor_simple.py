#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import JointState
from std_msgs.msg import String
from orchestrator.srv import GripperMonitorSimple, GripperMonitorSimpleResponse 

class GripperMonitorSimple: 
    def __init__(self):
        # Initialize node with the name 'gripper_monitor_node' to match YAML parameter namespace
        # and allow '~' access to parameters defined under 'gripper_monitor_node:' in the YAML.
        rospy.init_node('gripper_monitor_node', anonymous=True)

        # --- Shared ROS Resource Names (from global namespace) ---
        # These parameters are loaded directly into the global ROS Parameter Server namespace '/'.
        # They are accessed with rospy.get_param('param_name', default) (without leading /).
        self.joint_states_topic = rospy.get_param('joint_states_topic', "/joint_states")
        self.slippage_event_topic = rospy.get_param('slippage_event_topic', "/tiago_state_machine/event/slippage")
        self.gripper_monitor_service_name = rospy.get_param('gripper_monitor_control_service', "gripper_monitor/control")

        # --- Node-Specific Configuration (from private namespace) ---
        # These parameters are specific to THIS 'gripper_monitor_node' instance.
        # They are loaded into its private namespace and accessed with rospy.get_param('~param_name', default).
        self.gripper_right_joint_name = rospy.get_param('~gripper_right_joint_name', "gripper_right_finger_joint") 
        self.gripper_left_joint_name = rospy.get_param('~gripper_left_joint_name', "gripper_left_finger_joint")
        self.gripper_span_threshold = rospy.get_param('~gripper_span_threshold', 0.01) 
        self.slippage_debounce_count = rospy.get_param('~slippage_debounce_count', 5) 

        # Log the loaded parameters for debugging
        rospy.loginfo(f"Gripper Monitor Node ('{rospy.get_name()}') initialized with parameters:") # Use rospy.get_name() for clarity
        rospy.loginfo(f"  -- Shared ROS Resources (Global Access) --")
        rospy.loginfo(f"  Joint States Topic:        {self.joint_states_topic}")
        rospy.loginfo(f"  Slippage Event Topic:      {self.slippage_event_topic}")
        rospy.loginfo(f"  Monitor Service Name:      {self.gripper_monitor_service_name}")
        rospy.loginfo(f"  -- Node-Specific Configuration (Private Access) --")
        rospy.loginfo(f"  Right Joint Name:          {self.gripper_right_joint_name}")
        rospy.loginfo(f"  Left Joint Name:           {self.gripper_left_joint_name}")
        rospy.loginfo(f"  Span Threshold:            {self.gripper_span_threshold:.4f} m")
        rospy.loginfo(f"  Debounce Count:            {self.slippage_debounce_count}")
        
        # --- Internal State Variables (not configurable via rosparam) ---
        self.is_monitoring_active = False 
        self.slippage_counter = 0             
        self.last_joint_state_data = None 

        # --- ROS Subscribers ---
        # Use the parameter-loaded topic name
        rospy.Subscriber(self.joint_states_topic, JointState, self._joint_states_cb)

        # --- ROS Service Server ---
        # Use the parameter-loaded service name
        self.service = rospy.Service(self.gripper_monitor_service_name, GripperMonitorSimple, self._handle_monitor_control)

        # --- ROS Publishers ---
        # Use the parameter-loaded topic name
        self.slippage_event_pub = rospy.Publisher(self.slippage_event_topic, String, queue_size=10)

        rospy.loginfo("Gripper Monitor Simple Node (Static Span Check) initialized as Service Server.")


    def _handle_monitor_control(self, req):
        """Service handler for GripperMonitor requests."""
        response = GripperMonitorSimpleResponse()

        if req.enable_monitoring:
            if not self.is_monitoring_active:
                self.is_monitoring_active = True
                self.slippage_counter = 0 
                
                rospy.loginfo(f"Gripper monitoring ENABLED. Slippage detected if span <= {self.gripper_span_threshold:.4f} m.")
                
                response.success = True
                response.message = "Gripper monitoring started."
            else:
                response.success = True
                response.message = "Gripper monitoring already active."
        else: # Disable monitoring
            if self.is_monitoring_active:
                self.is_monitoring_active = False
                self.slippage_counter = 0 
                rospy.loginfo("Gripper monitoring DISABLED.")
                response.success = True
                response.message = "Gripper monitoring stopped."
            else:
                response.success = True
                response.message = "Gripper monitoring already inactive."
        
        return response

    def _joint_states_cb(self, msg):
        """Callback for /joint_states. This is where the core monitoring logic runs."""
        self.last_joint_state_data = msg 

        if not self.is_monitoring_active: 
            self.slippage_counter = 0 
            return

        try:
            # --- Retrieve Joint States for BOTH independent fingers ---
            current_right_pos = None
            current_left_pos = None
            
            # Find and get position for right finger
            try:
                right_joint_idx = self.last_joint_state_data.name.index(self.gripper_right_joint_name)
                current_right_pos = self.last_joint_state_data.position[right_joint_idx]
            except ValueError:
                rospy.logwarn_throttle(5.0, f"Right gripper joint '{self.gripper_right_joint_name}' not found in /joint_states. Cannot monitor span.")
                return 

            # Find and get position for left finger
            try:
                left_joint_idx = self.last_joint_state_data.name.index(self.gripper_left_joint_name)
                current_left_pos = self.last_joint_state_data.position[left_joint_idx]
            except ValueError:
                rospy.logwarn_throttle(5.0, f"Left gripper joint '{self.gripper_left_joint_name}' not found in /joint_states. Cannot monitor span.")
                return 
            
            # If we reach here, we have positions for both fingers
            gripper_span = current_right_pos + current_left_pos
            rospy.logdebug_throttle(1.0, f"Gripper Finger Pos: R={current_right_pos:.4f}m, L={current_left_pos:.4f}m | Span={gripper_span:.4f}m (Threshold={self.gripper_span_threshold:.4f}m)")


            slippage_detected_in_this_reading = False

            if gripper_span <= self.gripper_span_threshold:
                rospy.logdebug(f"Slippage condition met: Gripper span ({gripper_span:.4f}m) <= Threshold ({self.gripper_span_threshold:.4f}m).")
                slippage_detected_in_this_reading = True


            # --- Debouncing and Event Publication ---
            if slippage_detected_in_this_reading:
                self.slippage_counter += 1
                if self.slippage_counter >= self.slippage_debounce_count:
                    rospy.logwarn(f"SLIPPAGE DETECTED! Current Span: {gripper_span:.4f}m (Threshold: {self.gripper_span_threshold:.4f}m). Publishing slippage event to {self.slippage_event_topic}.")
                    self.slippage_event_pub.publish("SLIPPAGE_DETECTED")
                    
                    self.is_monitoring_active = False 
                    self.slippage_counter = 0 
            else:
                self.slippage_counter = 0 
        
        except IndexError:
            rospy.logwarn_throttle(5.0, f"Index error for gripper joint(s) in /joint_states message. Data mismatch?")
        except Exception as e:
            rospy.logerr_throttle(5.0, f"An unexpected error occurred in _joint_states_cb: {e}")


    def run(self):
        """Starts the ROS spin loop."""
        rospy.spin()

if __name__ == '__main__':
    try:
        monitor = GripperMonitorSimple()
        monitor.run()
    except rospy.ROSInterruptException:
        pass