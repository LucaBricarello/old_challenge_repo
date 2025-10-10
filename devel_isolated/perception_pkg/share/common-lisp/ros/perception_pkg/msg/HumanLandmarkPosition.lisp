; Auto-generated. Do not edit!


(cl:in-package perception_pkg-msg)


;//! \htmlinclude HumanLandmarkPosition.msg.html

(cl:defclass <HumanLandmarkPosition> (roslisp-msg-protocol:ros-message)
  ((label_landmark
    :reader label_landmark
    :initarg :label_landmark
    :type cl:string
    :initform "")
   (index_landmark
    :reader index_landmark
    :initarg :index_landmark
    :type cl:integer
    :initform 0)
   (point
    :reader point
    :initarg :point
    :type geometry_msgs-msg:PointStamped
    :initform (cl:make-instance 'geometry_msgs-msg:PointStamped)))
)

(cl:defclass HumanLandmarkPosition (<HumanLandmarkPosition>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <HumanLandmarkPosition>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'HumanLandmarkPosition)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name perception_pkg-msg:<HumanLandmarkPosition> is deprecated: use perception_pkg-msg:HumanLandmarkPosition instead.")))

(cl:ensure-generic-function 'label_landmark-val :lambda-list '(m))
(cl:defmethod label_landmark-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:label_landmark-val is deprecated.  Use perception_pkg-msg:label_landmark instead.")
  (label_landmark m))

(cl:ensure-generic-function 'index_landmark-val :lambda-list '(m))
(cl:defmethod index_landmark-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:index_landmark-val is deprecated.  Use perception_pkg-msg:index_landmark instead.")
  (index_landmark m))

(cl:ensure-generic-function 'point-val :lambda-list '(m))
(cl:defmethod point-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:point-val is deprecated.  Use perception_pkg-msg:point instead.")
  (point m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <HumanLandmarkPosition>) ostream)
  "Serializes a message object of type '<HumanLandmarkPosition>"
  (cl:let ((__ros_str_len (cl:length (cl:slot-value msg 'label_landmark))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) __ros_str_len) ostream))
  (cl:map cl:nil #'(cl:lambda (c) (cl:write-byte (cl:char-code c) ostream)) (cl:slot-value msg 'label_landmark))
  (cl:let* ((signed (cl:slot-value msg 'index_landmark)) (unsigned (cl:if (cl:< signed 0) (cl:+ signed 4294967296) signed)))
    (cl:write-byte (cl:ldb (cl:byte 8 0) unsigned) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) unsigned) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) unsigned) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) unsigned) ostream)
    )
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'point) ostream)
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <HumanLandmarkPosition>) istream)
  "Deserializes a message object of type '<HumanLandmarkPosition>"
    (cl:let ((__ros_str_len 0))
      (cl:setf (cl:ldb (cl:byte 8 0) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:slot-value msg 'label_landmark) (cl:make-string __ros_str_len))
      (cl:dotimes (__ros_str_idx __ros_str_len msg)
        (cl:setf (cl:char (cl:slot-value msg 'label_landmark) __ros_str_idx) (cl:code-char (cl:read-byte istream)))))
    (cl:let ((unsigned 0))
      (cl:setf (cl:ldb (cl:byte 8 0) unsigned) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) unsigned) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) unsigned) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) unsigned) (cl:read-byte istream))
      (cl:setf (cl:slot-value msg 'index_landmark) (cl:if (cl:< unsigned 2147483648) unsigned (cl:- unsigned 4294967296))))
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'point) istream)
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<HumanLandmarkPosition>)))
  "Returns string type for a message object of type '<HumanLandmarkPosition>"
  "perception_pkg/HumanLandmarkPosition")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'HumanLandmarkPosition)))
  "Returns string type for a message object of type 'HumanLandmarkPosition"
  "perception_pkg/HumanLandmarkPosition")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<HumanLandmarkPosition>)))
  "Returns md5sum for a message object of type '<HumanLandmarkPosition>"
  "bf225477f06d8801ee786ef03357fa27")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'HumanLandmarkPosition)))
  "Returns md5sum for a message object of type 'HumanLandmarkPosition"
  "bf225477f06d8801ee786ef03357fa27")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<HumanLandmarkPosition>)))
  "Returns full string definition for message of type '<HumanLandmarkPosition>"
  (cl:format cl:nil "string label_landmark~%int32 index_landmark~%geometry_msgs/PointStamped point~%~%~%~%================================================================================~%MSG: geometry_msgs/PointStamped~%# This represents a Point with reference coordinate frame and timestamp~%Header header~%Point point~%~%================================================================================~%MSG: std_msgs/Header~%# Standard metadata for higher-level stamped data types.~%# This is generally used to communicate timestamped data ~%# in a particular coordinate frame.~%# ~%# sequence ID: consecutively increasing ID ~%uint32 seq~%#Two-integer timestamp that is expressed as:~%# * stamp.sec: seconds (stamp_secs) since epoch (in Python the variable is called 'secs')~%# * stamp.nsec: nanoseconds since stamp_secs (in Python the variable is called 'nsecs')~%# time-handling sugar is provided by the client library~%time stamp~%#Frame this data is associated with~%string frame_id~%~%================================================================================~%MSG: geometry_msgs/Point~%# This contains the position of a point in free space~%float64 x~%float64 y~%float64 z~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'HumanLandmarkPosition)))
  "Returns full string definition for message of type 'HumanLandmarkPosition"
  (cl:format cl:nil "string label_landmark~%int32 index_landmark~%geometry_msgs/PointStamped point~%~%~%~%================================================================================~%MSG: geometry_msgs/PointStamped~%# This represents a Point with reference coordinate frame and timestamp~%Header header~%Point point~%~%================================================================================~%MSG: std_msgs/Header~%# Standard metadata for higher-level stamped data types.~%# This is generally used to communicate timestamped data ~%# in a particular coordinate frame.~%# ~%# sequence ID: consecutively increasing ID ~%uint32 seq~%#Two-integer timestamp that is expressed as:~%# * stamp.sec: seconds (stamp_secs) since epoch (in Python the variable is called 'secs')~%# * stamp.nsec: nanoseconds since stamp_secs (in Python the variable is called 'nsecs')~%# time-handling sugar is provided by the client library~%time stamp~%#Frame this data is associated with~%string frame_id~%~%================================================================================~%MSG: geometry_msgs/Point~%# This contains the position of a point in free space~%float64 x~%float64 y~%float64 z~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <HumanLandmarkPosition>))
  (cl:+ 0
     4 (cl:length (cl:slot-value msg 'label_landmark))
     4
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'point))
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <HumanLandmarkPosition>))
  "Converts a ROS message object to a list"
  (cl:list 'HumanLandmarkPosition
    (cl:cons ':label_landmark (label_landmark msg))
    (cl:cons ':index_landmark (index_landmark msg))
    (cl:cons ':point (point msg))
))
