; Auto-generated. Do not edit!


(cl:in-package perception_pkg-srv)


;//! \htmlinclude GetTablePlane-request.msg.html

(cl:defclass <GetTablePlane-request> (roslisp-msg-protocol:ros-message)
  ()
)

(cl:defclass GetTablePlane-request (<GetTablePlane-request>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <GetTablePlane-request>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'GetTablePlane-request)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name perception_pkg-srv:<GetTablePlane-request> is deprecated: use perception_pkg-srv:GetTablePlane-request instead.")))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <GetTablePlane-request>) ostream)
  "Serializes a message object of type '<GetTablePlane-request>"
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <GetTablePlane-request>) istream)
  "Deserializes a message object of type '<GetTablePlane-request>"
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<GetTablePlane-request>)))
  "Returns string type for a service object of type '<GetTablePlane-request>"
  "perception_pkg/GetTablePlaneRequest")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'GetTablePlane-request)))
  "Returns string type for a service object of type 'GetTablePlane-request"
  "perception_pkg/GetTablePlaneRequest")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<GetTablePlane-request>)))
  "Returns md5sum for a message object of type '<GetTablePlane-request>"
  "6ac89e5c868fc3afc29ffeac5742fe93")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'GetTablePlane-request)))
  "Returns md5sum for a message object of type 'GetTablePlane-request"
  "6ac89e5c868fc3afc29ffeac5742fe93")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<GetTablePlane-request>)))
  "Returns full string definition for message of type '<GetTablePlane-request>"
  (cl:format cl:nil "# richiesta vuota~%~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'GetTablePlane-request)))
  "Returns full string definition for message of type 'GetTablePlane-request"
  (cl:format cl:nil "# richiesta vuota~%~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <GetTablePlane-request>))
  (cl:+ 0
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <GetTablePlane-request>))
  "Converts a ROS message object to a list"
  (cl:list 'GetTablePlane-request
))
;//! \htmlinclude GetTablePlane-response.msg.html

(cl:defclass <GetTablePlane-response> (roslisp-msg-protocol:ros-message)
  ((normal
    :reader normal
    :initarg :normal
    :type geometry_msgs-msg:Vector3
    :initform (cl:make-instance 'geometry_msgs-msg:Vector3))
   (d
    :reader d
    :initarg :d
    :type cl:float
    :initform 0.0)
   (table_center
    :reader table_center
    :initarg :table_center
    :type geometry_msgs-msg:Vector3
    :initform (cl:make-instance 'geometry_msgs-msg:Vector3)))
)

(cl:defclass GetTablePlane-response (<GetTablePlane-response>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <GetTablePlane-response>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'GetTablePlane-response)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name perception_pkg-srv:<GetTablePlane-response> is deprecated: use perception_pkg-srv:GetTablePlane-response instead.")))

(cl:ensure-generic-function 'normal-val :lambda-list '(m))
(cl:defmethod normal-val ((m <GetTablePlane-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-srv:normal-val is deprecated.  Use perception_pkg-srv:normal instead.")
  (normal m))

(cl:ensure-generic-function 'd-val :lambda-list '(m))
(cl:defmethod d-val ((m <GetTablePlane-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-srv:d-val is deprecated.  Use perception_pkg-srv:d instead.")
  (d m))

(cl:ensure-generic-function 'table_center-val :lambda-list '(m))
(cl:defmethod table_center-val ((m <GetTablePlane-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader perception_pkg-srv:table_center-val is deprecated.  Use perception_pkg-srv:table_center instead.")
  (table_center m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <GetTablePlane-response>) ostream)
  "Serializes a message object of type '<GetTablePlane-response>"
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'normal) ostream)
  (cl:let ((bits (roslisp-utils:encode-double-float-bits (cl:slot-value msg 'd))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 32) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 40) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 48) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 56) bits) ostream))
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'table_center) ostream)
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <GetTablePlane-response>) istream)
  "Deserializes a message object of type '<GetTablePlane-response>"
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'normal) istream)
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 32) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 40) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 48) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 56) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'd) (roslisp-utils:decode-double-float-bits bits)))
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'table_center) istream)
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<GetTablePlane-response>)))
  "Returns string type for a service object of type '<GetTablePlane-response>"
  "perception_pkg/GetTablePlaneResponse")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'GetTablePlane-response)))
  "Returns string type for a service object of type 'GetTablePlane-response"
  "perception_pkg/GetTablePlaneResponse")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<GetTablePlane-response>)))
  "Returns md5sum for a message object of type '<GetTablePlane-response>"
  "6ac89e5c868fc3afc29ffeac5742fe93")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'GetTablePlane-response)))
  "Returns md5sum for a message object of type 'GetTablePlane-response"
  "6ac89e5c868fc3afc29ffeac5742fe93")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<GetTablePlane-response>)))
  "Returns full string definition for message of type '<GetTablePlane-response>"
  (cl:format cl:nil "~%# risposta~%~%geometry_msgs/Vector3 normal~%float64 d~%geometry_msgs/Vector3 table_center~%~%~%================================================================================~%MSG: geometry_msgs/Vector3~%# This represents a vector in free space. ~%# It is only meant to represent a direction. Therefore, it does not~%# make sense to apply a translation to it (e.g., when applying a ~%# generic rigid transformation to a Vector3, tf2 will only apply the~%# rotation). If you want your data to be translatable too, use the~%# geometry_msgs/Point message instead.~%~%float64 x~%float64 y~%float64 z~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'GetTablePlane-response)))
  "Returns full string definition for message of type 'GetTablePlane-response"
  (cl:format cl:nil "~%# risposta~%~%geometry_msgs/Vector3 normal~%float64 d~%geometry_msgs/Vector3 table_center~%~%~%================================================================================~%MSG: geometry_msgs/Vector3~%# This represents a vector in free space. ~%# It is only meant to represent a direction. Therefore, it does not~%# make sense to apply a translation to it (e.g., when applying a ~%# generic rigid transformation to a Vector3, tf2 will only apply the~%# rotation). If you want your data to be translatable too, use the~%# geometry_msgs/Point message instead.~%~%float64 x~%float64 y~%float64 z~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <GetTablePlane-response>))
  (cl:+ 0
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'normal))
     8
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'table_center))
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <GetTablePlane-response>))
  "Converts a ROS message object to a list"
  (cl:list 'GetTablePlane-response
    (cl:cons ':normal (normal msg))
    (cl:cons ':d (d msg))
    (cl:cons ':table_center (table_center msg))
))
(cl:defmethod roslisp-msg-protocol:service-request-type ((msg (cl:eql 'GetTablePlane)))
  'GetTablePlane-request)
(cl:defmethod roslisp-msg-protocol:service-response-type ((msg (cl:eql 'GetTablePlane)))
  'GetTablePlane-response)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'GetTablePlane)))
  "Returns string type for a service object of type '<GetTablePlane>"
  "perception_pkg/GetTablePlane")