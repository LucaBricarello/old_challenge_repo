;; Auto-generated. Do not edit!


(when (boundp 'perception_pkg::HumanLandmarkPosition)
  (if (not (find-package "PERCEPTION_PKG"))
    (make-package "PERCEPTION_PKG"))
  (shadow 'HumanLandmarkPosition (find-package "PERCEPTION_PKG")))
(unless (find-package "PERCEPTION_PKG::HUMANLANDMARKPOSITION")
  (make-package "PERCEPTION_PKG::HUMANLANDMARKPOSITION"))

(in-package "ROS")
;;//! \htmlinclude HumanLandmarkPosition.msg.html
(if (not (find-package "GEOMETRY_MSGS"))
  (ros::roseus-add-msgs "geometry_msgs"))


(defclass perception_pkg::HumanLandmarkPosition
  :super ros::object
  :slots (_label_landmark _index_landmark _point ))

(defmethod perception_pkg::HumanLandmarkPosition
  (:init
   (&key
    ((:label_landmark __label_landmark) "")
    ((:index_landmark __index_landmark) 0)
    ((:point __point) (instance geometry_msgs::PointStamped :init))
    )
   (send-super :init)
   (setq _label_landmark (string __label_landmark))
   (setq _index_landmark (round __index_landmark))
   (setq _point __point)
   self)
  (:label_landmark
   (&optional __label_landmark)
   (if __label_landmark (setq _label_landmark __label_landmark)) _label_landmark)
  (:index_landmark
   (&optional __index_landmark)
   (if __index_landmark (setq _index_landmark __index_landmark)) _index_landmark)
  (:point
   (&rest __point)
   (if (keywordp (car __point))
       (send* _point __point)
     (progn
       (if __point (setq _point (car __point)))
       _point)))
  (:serialization-length
   ()
   (+
    ;; string _label_landmark
    4 (length _label_landmark)
    ;; int32 _index_landmark
    4
    ;; geometry_msgs/PointStamped _point
    (send _point :serialization-length)
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; string _label_landmark
       (write-long (length _label_landmark) s) (princ _label_landmark s)
     ;; int32 _index_landmark
       (write-long _index_landmark s)
     ;; geometry_msgs/PointStamped _point
       (send _point :serialize s)
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; string _label_landmark
     (let (n) (setq n (sys::peek buf ptr- :integer)) (incf ptr- 4) (setq _label_landmark (subseq buf ptr- (+ ptr- n))) (incf ptr- n))
   ;; int32 _index_landmark
     (setq _index_landmark (sys::peek buf ptr- :integer)) (incf ptr- 4)
   ;; geometry_msgs/PointStamped _point
     (send _point :deserialize buf ptr-) (incf ptr- (send _point :serialization-length))
   ;;
   self)
  )

(setf (get perception_pkg::HumanLandmarkPosition :md5sum-) "bf225477f06d8801ee786ef03357fa27")
(setf (get perception_pkg::HumanLandmarkPosition :datatype-) "perception_pkg/HumanLandmarkPosition")
(setf (get perception_pkg::HumanLandmarkPosition :definition-)
      "string label_landmark
int32 index_landmark
geometry_msgs/PointStamped point



================================================================================
MSG: geometry_msgs/PointStamped
# This represents a Point with reference coordinate frame and timestamp
Header header
Point point

================================================================================
MSG: std_msgs/Header
# Standard metadata for higher-level stamped data types.
# This is generally used to communicate timestamped data 
# in a particular coordinate frame.
# 
# sequence ID: consecutively increasing ID 
uint32 seq
#Two-integer timestamp that is expressed as:
# * stamp.sec: seconds (stamp_secs) since epoch (in Python the variable is called 'secs')
# * stamp.nsec: nanoseconds since stamp_secs (in Python the variable is called 'nsecs')
# time-handling sugar is provided by the client library
time stamp
#Frame this data is associated with
string frame_id

================================================================================
MSG: geometry_msgs/Point
# This contains the position of a point in free space
float64 x
float64 y
float64 z

")



(provide :perception_pkg/HumanLandmarkPosition "bf225477f06d8801ee786ef03357fa27")


