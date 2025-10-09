; Auto-generated. Do not edit!


(cl:in-package perception_pkg-msg)


;//! \htmlinclude HumanLandmarkPosition.msg.html

(cl:defclass <HumanLandmarkPosition> (roslisp-msg-protocol:ros-message)
  ((header
    :reader header
    :initarg :header
    :type std_msgs-msg:Header
    :initform (cl:make-instance 'std_msgs-msg:Header))
   (label_landmark
    :reader label_landmark
    :initarg :label_landmark
    :type cl:string
    :initform "")
   (index_landmark
    :reader index_landmark
    :initarg :index_landmark
    :type cl:integer
    :initform 0)
   (x_pos
    :reader x_pos
    :initarg :x_pos
    :type cl:float
    :initform 0.0)
   (y_pos
    :reader y_pos
    :initarg :y_pos
    :type cl:float
    :initform 0.0)
   (z_pos
    :reader z_pos
    :initarg :z_pos
    :type cl:float
    :initform 0.0))
)

(cl:defclass HumanLandmarkPosition (<HumanLandmarkPosition>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <HumanLandmarkPosition>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'HumanLandmarkPosition)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name perception_pkg-msg:<HumanLandmarkPosition> is deprecated: use perception_pkg-msg:HumanLandmarkPosition instead.")))

(cl:ensure-generic-function 'header-val :lambda-list '(m))
(cl:defmethod header-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:header-val is deprecated.  Use perception_pkg-msg:header instead.")
  (header m))

(cl:ensure-generic-function 'label_landmark-val :lambda-list '(m))
(cl:defmethod label_landmark-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:label_landmark-val is deprecated.  Use perception_pkg-msg:label_landmark instead.")
  (label_landmark m))

(cl:ensure-generic-function 'index_landmark-val :lambda-list '(m))
(cl:defmethod index_landmark-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:index_landmark-val is deprecated.  Use perception_pkg-msg:index_landmark instead.")
  (index_landmark m))

(cl:ensure-generic-function 'x_pos-val :lambda-list '(m))
(cl:defmethod x_pos-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:x_pos-val is deprecated.  Use perception_pkg-msg:x_pos instead.")
  (x_pos m))

(cl:ensure-generic-function 'y_pos-val :lambda-list '(m))
(cl:defmethod y_pos-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:y_pos-val is deprecated.  Use perception_pkg-msg:y_pos instead.")
  (y_pos m))

(cl:ensure-generic-function 'z_pos-val :lambda-list '(m))
(cl:defmethod z_pos-val ((m <HumanLandmarkPosition>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-msg:z_pos-val is deprecated.  Use perception_pkg-msg:z_pos instead.")
  (z_pos m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <HumanLandmarkPosition>) ostream)
  "Serializes a message object of type '<HumanLandmarkPosition>"
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'header) ostream)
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
  (cl:let ((bits (roslisp-utils:encode-single-float-bits (cl:slot-value msg 'x_pos))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream))
  (cl:let ((bits (roslisp-utils:encode-single-float-bits (cl:slot-value msg 'y_pos))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream))
  (cl:let ((bits (roslisp-utils:encode-single-float-bits (cl:slot-value msg 'z_pos))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream))
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <HumanLandmarkPosition>) istream)
  "Deserializes a message object of type '<HumanLandmarkPosition>"
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'header) istream)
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
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'x_pos) (roslisp-utils:decode-single-float-bits bits)))
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'y_pos) (roslisp-utils:decode-single-float-bits bits)))
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'z_pos) (roslisp-utils:decode-single-float-bits bits)))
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
  "0a115d72fea0b010430d9149928c878e")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'HumanLandmarkPosition)))
  "Returns md5sum for a message object of type 'HumanLandmarkPosition"
  "0a115d72fea0b010430d9149928c878e")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<HumanLandmarkPosition>)))
  "Returns full string definition for message of type '<HumanLandmarkPosition>"
  (cl:format cl:nil "std_msgs/Header header~%string label_landmark~%int32 index_landmark~%~%float32 x_pos~%float32 y_pos~%float32 z_pos~%================================================================================~%MSG: std_msgs/Header~%# Standard metadata for higher-level stamped data types.~%# This is generally used to communicate timestamped data ~%# in a particular coordinate frame.~%# ~%# sequence ID: consecutively increasing ID ~%uint32 seq~%#Two-integer timestamp that is expressed as:~%# * stamp.sec: seconds (stamp_secs) since epoch (in Python the variable is called 'secs')~%# * stamp.nsec: nanoseconds since stamp_secs (in Python the variable is called 'nsecs')~%# time-handling sugar is provided by the client library~%time stamp~%#Frame this data is associated with~%string frame_id~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'HumanLandmarkPosition)))
  "Returns full string definition for message of type 'HumanLandmarkPosition"
  (cl:format cl:nil "std_msgs/Header header~%string label_landmark~%int32 index_landmark~%~%float32 x_pos~%float32 y_pos~%float32 z_pos~%================================================================================~%MSG: std_msgs/Header~%# Standard metadata for higher-level stamped data types.~%# This is generally used to communicate timestamped data ~%# in a particular coordinate frame.~%# ~%# sequence ID: consecutively increasing ID ~%uint32 seq~%#Two-integer timestamp that is expressed as:~%# * stamp.sec: seconds (stamp_secs) since epoch (in Python the variable is called 'secs')~%# * stamp.nsec: nanoseconds since stamp_secs (in Python the variable is called 'nsecs')~%# time-handling sugar is provided by the client library~%time stamp~%#Frame this data is associated with~%string frame_id~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <HumanLandmarkPosition>))
  (cl:+ 0
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'header))
     4 (cl:length (cl:slot-value msg 'label_landmark))
     4
     4
     4
     4
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <HumanLandmarkPosition>))
  "Converts a ROS message object to a list"
  (cl:list 'HumanLandmarkPosition
    (cl:cons ':header (header msg))
    (cl:cons ':label_landmark (label_landmark msg))
    (cl:cons ':index_landmark (index_landmark msg))
    (cl:cons ':x_pos (x_pos msg))
    (cl:cons ':y_pos (y_pos msg))
    (cl:cons ':z_pos (z_pos msg))
))
