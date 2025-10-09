; Auto-generated. Do not edit!


(cl:in-package perception_pkg-srv)


;//! \htmlinclude GetGraspPose-request.msg.html

(cl:defclass <GetGraspPose-request> (roslisp-msg-protocol:ros-message)
  ((selected_tool
    :reader selected_tool
    :initarg :selected_tool
    :type cl:string
    :initform ""))
)

(cl:defclass GetGraspPose-request (<GetGraspPose-request>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <GetGraspPose-request>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'GetGraspPose-request)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name perception_pkg-srv:<GetGraspPose-request> is deprecated: use perception_pkg-srv:GetGraspPose-request instead.")))

(cl:ensure-generic-function 'selected_tool-val :lambda-list '(m))
(cl:defmethod selected_tool-val ((m <GetGraspPose-request>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-srv:selected_tool-val is deprecated.  Use perception_pkg-srv:selected_tool instead.")
  (selected_tool m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <GetGraspPose-request>) ostream)
  "Serializes a message object of type '<GetGraspPose-request>"
  (cl:let ((__ros_str_len (cl:length (cl:slot-value msg 'selected_tool))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) __ros_str_len) ostream))
  (cl:map cl:nil #'(cl:lambda (c) (cl:write-byte (cl:char-code c) ostream)) (cl:slot-value msg 'selected_tool))
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <GetGraspPose-request>) istream)
  "Deserializes a message object of type '<GetGraspPose-request>"
    (cl:let ((__ros_str_len 0))
      (cl:setf (cl:ldb (cl:byte 8 0) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:slot-value msg 'selected_tool) (cl:make-string __ros_str_len))
      (cl:dotimes (__ros_str_idx __ros_str_len msg)
        (cl:setf (cl:char (cl:slot-value msg 'selected_tool) __ros_str_idx) (cl:code-char (cl:read-byte istream)))))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<GetGraspPose-request>)))
  "Returns string type for a service object of type '<GetGraspPose-request>"
  "perception_pkg/GetGraspPoseRequest")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'GetGraspPose-request)))
  "Returns string type for a service object of type 'GetGraspPose-request"
  "perception_pkg/GetGraspPoseRequest")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<GetGraspPose-request>)))
  "Returns md5sum for a message object of type '<GetGraspPose-request>"
  "a9d5fb8ce6dceba07ea020e84324f10b")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'GetGraspPose-request)))
  "Returns md5sum for a message object of type 'GetGraspPose-request"
  "a9d5fb8ce6dceba07ea020e84324f10b")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<GetGraspPose-request>)))
  "Returns full string definition for message of type '<GetGraspPose-request>"
  (cl:format cl:nil "# request~%string selected_tool~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'GetGraspPose-request)))
  "Returns full string definition for message of type 'GetGraspPose-request"
  (cl:format cl:nil "# request~%string selected_tool~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <GetGraspPose-request>))
  (cl:+ 0
     4 (cl:length (cl:slot-value msg 'selected_tool))
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <GetGraspPose-request>))
  "Converts a ROS message object to a list"
  (cl:list 'GetGraspPose-request
    (cl:cons ':selected_tool (selected_tool msg))
))
;//! \htmlinclude GetGraspPose-response.msg.html

(cl:defclass <GetGraspPose-response> (roslisp-msg-protocol:ros-message)
  ((pose
    :reader pose
    :initarg :pose
    :type geometry_msgs-msg:PoseStamped
    :initform (cl:make-instance 'geometry_msgs-msg:PoseStamped))
   (success
    :reader success
    :initarg :success
    :type cl:boolean
    :initform cl:nil)
   (message
    :reader message
    :initarg :message
    :type cl:string
    :initform ""))
)

(cl:defclass GetGraspPose-response (<GetGraspPose-response>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <GetGraspPose-response>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'GetGraspPose-response)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name perception_pkg-srv:<GetGraspPose-response> is deprecated: use perception_pkg-srv:GetGraspPose-response instead.")))

(cl:ensure-generic-function 'pose-val :lambda-list '(m))
(cl:defmethod pose-val ((m <GetGraspPose-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-srv:pose-val is deprecated.  Use perception_pkg-srv:pose instead.")
  (pose m))

(cl:ensure-generic-function 'success-val :lambda-list '(m))
(cl:defmethod success-val ((m <GetGraspPose-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-srv:success-val is deprecated.  Use perception_pkg-srv:success instead.")
  (success m))

(cl:ensure-generic-function 'message-val :lambda-list '(m))
(cl:defmethod message-val ((m <GetGraspPose-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-srv:message-val is deprecated.  Use perception_pkg-srv:message instead.")
  (message m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <GetGraspPose-response>) ostream)
  "Serializes a message object of type '<GetGraspPose-response>"
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'pose) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:if (cl:slot-value msg 'success) 1 0)) ostream)
  (cl:let ((__ros_str_len (cl:length (cl:slot-value msg 'message))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) __ros_str_len) ostream))
  (cl:map cl:nil #'(cl:lambda (c) (cl:write-byte (cl:char-code c) ostream)) (cl:slot-value msg 'message))
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <GetGraspPose-response>) istream)
  "Deserializes a message object of type '<GetGraspPose-response>"
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'pose) istream)
    (cl:setf (cl:slot-value msg 'success) (cl:not (cl:zerop (cl:read-byte istream))))
    (cl:let ((__ros_str_len 0))
      (cl:setf (cl:ldb (cl:byte 8 0) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:slot-value msg 'message) (cl:make-string __ros_str_len))
      (cl:dotimes (__ros_str_idx __ros_str_len msg)
        (cl:setf (cl:char (cl:slot-value msg 'message) __ros_str_idx) (cl:code-char (cl:read-byte istream)))))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<GetGraspPose-response>)))
  "Returns string type for a service object of type '<GetGraspPose-response>"
  "perception_pkg/GetGraspPoseResponse")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'GetGraspPose-response)))
  "Returns string type for a service object of type 'GetGraspPose-response"
  "perception_pkg/GetGraspPoseResponse")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<GetGraspPose-response>)))
  "Returns md5sum for a message object of type '<GetGraspPose-response>"
  "a9d5fb8ce6dceba07ea020e84324f10b")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'GetGraspPose-response)))
  "Returns md5sum for a message object of type 'GetGraspPose-response"
  "a9d5fb8ce6dceba07ea020e84324f10b")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<GetGraspPose-response>)))
  "Returns full string definition for message of type '<GetGraspPose-response>"
  (cl:format cl:nil "# responde~%geometry_msgs/PoseStamped pose~%bool success~%string message~%~%~%================================================================================~%MSG: geometry_msgs/PoseStamped~%# A Pose with reference coordinate frame and timestamp~%Header header~%Pose pose~%~%================================================================================~%MSG: std_msgs/Header~%# Standard metadata for higher-level stamped data types.~%# This is generally used to communicate timestamped data ~%# in a particular coordinate frame.~%# ~%# sequence ID: consecutively increasing ID ~%uint32 seq~%#Two-integer timestamp that is expressed as:~%# * stamp.sec: seconds (stamp_secs) since epoch (in Python the variable is called 'secs')~%# * stamp.nsec: nanoseconds since stamp_secs (in Python the variable is called 'nsecs')~%# time-handling sugar is provided by the client library~%time stamp~%#Frame this data is associated with~%string frame_id~%~%================================================================================~%MSG: geometry_msgs/Pose~%# A representation of pose in free space, composed of position and orientation. ~%Point position~%Quaternion orientation~%~%================================================================================~%MSG: geometry_msgs/Point~%# This contains the position of a point in free space~%float64 x~%float64 y~%float64 z~%~%================================================================================~%MSG: geometry_msgs/Quaternion~%# This represents an orientation in free space in quaternion form.~%~%float64 x~%float64 y~%float64 z~%float64 w~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'GetGraspPose-response)))
  "Returns full string definition for message of type 'GetGraspPose-response"
  (cl:format cl:nil "# responde~%geometry_msgs/PoseStamped pose~%bool success~%string message~%~%~%================================================================================~%MSG: geometry_msgs/PoseStamped~%# A Pose with reference coordinate frame and timestamp~%Header header~%Pose pose~%~%================================================================================~%MSG: std_msgs/Header~%# Standard metadata for higher-level stamped data types.~%# This is generally used to communicate timestamped data ~%# in a particular coordinate frame.~%# ~%# sequence ID: consecutively increasing ID ~%uint32 seq~%#Two-integer timestamp that is expressed as:~%# * stamp.sec: seconds (stamp_secs) since epoch (in Python the variable is called 'secs')~%# * stamp.nsec: nanoseconds since stamp_secs (in Python the variable is called 'nsecs')~%# time-handling sugar is provided by the client library~%time stamp~%#Frame this data is associated with~%string frame_id~%~%================================================================================~%MSG: geometry_msgs/Pose~%# A representation of pose in free space, composed of position and orientation. ~%Point position~%Quaternion orientation~%~%================================================================================~%MSG: geometry_msgs/Point~%# This contains the position of a point in free space~%float64 x~%float64 y~%float64 z~%~%================================================================================~%MSG: geometry_msgs/Quaternion~%# This represents an orientation in free space in quaternion form.~%~%float64 x~%float64 y~%float64 z~%float64 w~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <GetGraspPose-response>))
  (cl:+ 0
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'pose))
     1
     4 (cl:length (cl:slot-value msg 'message))
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <GetGraspPose-response>))
  "Converts a ROS message object to a list"
  (cl:list 'GetGraspPose-response
    (cl:cons ':pose (pose msg))
    (cl:cons ':success (success msg))
    (cl:cons ':message (message msg))
))
(cl:defmethod roslisp-msg-protocol:service-request-type ((msg (cl:eql 'GetGraspPose)))
  'GetGraspPose-request)
(cl:defmethod roslisp-msg-protocol:service-response-type ((msg (cl:eql 'GetGraspPose)))
  'GetGraspPose-response)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'GetGraspPose)))
  "Returns string type for a service object of type '<GetGraspPose>"
  "perception_pkg/GetGraspPose")