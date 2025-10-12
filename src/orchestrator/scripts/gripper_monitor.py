#!/usr/bin/env python3
import rospy
from sensor_msgs.msg import JointState
from std_msgs.msg import String
from orchestrator.srv import GripperMonitor, GripperMonitorResponse 

class GripperMonitor: 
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
        self.span_slippage_tolerance = rospy.get_param('~span_slippage_tolerance', 0.01)
        self.min_absolute_effort_for_slippage = rospy.get_param('~min_absolute_effort_for_slippage', 0.05)
        self.slippage_debounce_count = rospy.get_param('~slippage_debounce_count', 5) 
        # For simplicity, for now we only monitor the effort of one finger:
        self.monitored_effort_joint = self.gripper_right_joint_name     # Joint to monitor effort from

        # Log the loaded parameters for debugging
        rospy.loginfo(f"Gripper Monitor Node ('{rospy.get_name()}') initialized with parameters:") # Use rospy.get_name() for clarity
        rospy.loginfo(f"  -- Shared ROS Resources (Global Access) --")
        rospy.loginfo(f"  Joint States Topic:        {self.joint_states_topic}")
        rospy.loginfo(f"  Slippage Event Topic:      {self.slippage_event_topic}")
        rospy.loginfo(f"  Monitor Service Name:      {self.gripper_monitor_service_name}")
        rospy.loginfo(f"  -- Node-Specific Configuration (Private Access) --")
        rospy.loginfo(f"  Right Joint Name:          {self.gripper_right_joint_name}")
        rospy.loginfo(f"  Left Joint Name:           {self.gripper_left_joint_name}")
        rospy.loginfo(f"  Span Slippage Tolerance:   {self.span_slippage_tolerance:.4f} m")
        rospy.loginfo(f"  Min Absolute Effort:       {self.min_absolute_effort_for_slippage:.4f} m")
        rospy.loginfo(f"  Debounce Count:            {self.slippage_debounce_count}")

        # --- Internal State Variables ---
        self.is_monitoring_active = False # Controls if /joint_states is actively checked
        self.slippage_counter = 0             
        self.last_joint_state_data = None # Stores the most recent /joint_states message

        # Active thresholds, dynamically set by service request
        self.active_expected_span = None # Set by service request
        self.active_span_threshold = None # Calculated from active_expected_span

        # --- ROS Subscribers ---
        # Use the parameter-loaded topic name
        rospy.Subscriber(self.joint_states_topic, JointState, self._joint_states_cb)

        # --- ROS Service Server ---
        # Use the parameter-loaded service name
        self.service = rospy.Service(self.gripper_monitor_service_name, GripperMonitor, self._handle_monitor_control)

        # --- ROS Publishers ---
        # Use the parameter-loaded topic name
        self.slippage_event_pub = rospy.Publisher(self.slippage_event_topic, String, queue_size=10)

        rospy.loginfo("Gripper Monitor Node (Dynamic Span & Effort Check) initialized as Service Server.")

    def _handle_monitor_control(self, req):
        """Service handler for GripperMonitorControl requests."""
        response = GripperMonitorResponse()

        if req.enable_monitoring:
            if not self.is_monitoring_active:
                # Store the expected span from the request
                self.active_expected_span = req.expected_span
                
                # Calculate the dynamic span threshold
                self.active_span_threshold = self.active_expected_span - self.span_slippage_tolerance
                
                # Input validation for span threshold
                if self.active_span_threshold <= 0:
                    rospy.logwarn(f"Calculated span threshold ({self.active_span_threshold:.4f}m) is non-positive. "
                                   "This indicates expected_span is too small or span_slippage_tolerance is too large. "
                                   "Disabling monitoring for safety.")
                    response.success = False
                    response.message = "Invalid span threshold calculated. Monitoring not started."
                    return response

                self.is_monitoring_active = True
                self.slippage_counter = 0 # Reset counter when monitoring begins
                
                rospy.loginfo(f"Gripper monitoring ENABLED. Expected Span: {self.active_expected_span:.4f}m. "
                              f"Span Threshold: {self.active_span_threshold:.4f}m (Expected - {self.span_slippage_tolerance:.4f}m). "
                              f"Effort Threshold: {self.min_absolute_effort_for_slippage:.4f}Nm.")
                
                response.success = True
                response.message = "Gripper monitoring started."
            else:
                response.success = True
                response.message = "Gripper monitoring already active."
        else: # Disable monitoring
            if self.is_monitoring_active:
                self.is_monitoring_active = False
                self.slippage_counter = 0 # Reset counter
                self.active_expected_span = None # Clear active span
                self.active_span_threshold = None # Clear active threshold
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

        # Ensure we have a valid active_span_threshold (should be set when monitoring starts)
        if self.active_span_threshold is None:
            rospy.logwarn_throttle(2.0, "Monitoring active but active_span_threshold is not set. Disabling monitoring.")
            self.is_monitoring_active = False
            self.slippage_counter = 0
            return

        try:
            # --- Retrieve Joint States ---
            # Positions for both fingers to calculate span
            try:
                right_joint_idx = self.last_joint_state_data.name.index(self.gripper_right_joint_name)
                current_right_pos = self.last_joint_state_data.position[right_joint_idx]
            except ValueError:
                rospy.logwarn_throttle(5.0, f"Right gripper joint '{self.gripper_right_joint_name}' not found in /joint_states. Cannot monitor span.")
                return # Cannot proceed without essential data

            try:
                left_joint_idx = self.last_joint_state_data.name.index(self.gripper_left_joint_name)
                current_left_pos = self.last_joint_state_data.position[left_joint_idx]
            except ValueError:
                rospy.logwarn_throttle(5.0, f"Left gripper joint '{self.gripper_left_joint_name}' not found in /joint_states. Cannot monitor span.")
                return # Cannot proceed without essential data
            
            # Effort from the designated joint
            try:
                effort_joint_idx = self.last_joint_state_data.name.index(self.monitored_effort_joint)
                current_effort = self.last_joint_state_data.effort[effort_joint_idx]
            except ValueError:
                rospy.logwarn_throttle(5.0, f"Monitored effort joint '{self.monitored_effort_joint}' not found in /joint_states. Cannot monitor effort.")
                # This is a critical error for robust monitoring, consider returning
                current_effort = 0.0 # Default to 0 to potentially trigger slippage if no effort data

            # Calculate the current gripper span
            current_span = current_right_pos + current_left_pos
            
            rospy.logdebug_throttle(1.0, f"Gripper Status: Span={current_span:.4f}m (Exp:{self.active_expected_span:.4f}m, Thresh:{self.active_span_threshold:.4f}m) | "
                                        f"Effort={current_effort:.4f}Nm (Thresh:{self.min_absolute_effort_for_slippage:.4f}Nm)")

            slippage_detected_in_this_reading = False

            # --- Slippage Detection Logic ---
            # Condition 1: Span Check - Has the gripper closed too much from its expected span?
            if current_span <= self.active_span_threshold:
                rospy.logdebug(f"Slippage Condition (Span) met: Current Span ({current_span:.4f}m) <= Threshold ({self.active_span_threshold:.4f}m).")
                slippage_detected_in_this_reading = True
            
            # Condition 2: Effort Check - Has the effort dropped significantly (gripper effectively empty)?
            # This is an absolute check for the gripper acting as if no object is present.
            if current_effort < self.min_absolute_effort_for_slippage:
                rospy.logdebug(f"Slippage Condition (Effort) met: Current Effort ({current_effort:.4f}Nm) < Threshold ({self.min_absolute_effort_for_slippage:.4f}Nm).")
                slippage_detected_in_this_reading = True

            # --- Debouncing and Event Publication ---
            if slippage_detected_in_this_reading:
                self.slippage_counter += 1
                if self.slippage_counter >= self.slippage_debounce_count:
                    rospy.logwarn(f"SLIPPAGE DETECTED! Span: {current_span:.4f}m (Thresh:{self.active_span_threshold:.4f}m), Effort: {current_effort:.4f}Nm (Thresh:{self.min_absolute_effort_for_slippage:.4f}Nm). Publishing slippage event.")
                    self.slippage_event_pub.publish("SLIPPAGE_DETECTED")
                    
                    # After detecting slippage, disable monitoring and reset internal state.
                    # It's up to the orchestrator to re-enable it after recovery.
                    self.is_monitoring_active = False 
                    self.slippage_counter = 0 
                    self.active_expected_span = None # Clear active span
                    self.active_span_threshold = None # Clear active threshold
            else:
                self.slippage_counter = 0 
        
        except (ValueError, IndexError) as e:
            # Catch block for missing joint names or index issues
            rospy.logwarn_throttle(5.0, f"Joint data error: {e}. Ensure joint names are correct and data is consistent in /joint_states.")
        except Exception as e:
            rospy.logerr_throttle(5.0, f"An unexpected error occurred in _joint_states_cb: {e}")


    def run(self):
        """Starts the ROS spin loop."""
        rospy.spin()

if __name__ == '__main__':
    try:
        monitor = GripperMonitor()
        monitor.run()
    except rospy.ROSInterruptException:
        pass