;; Auto-generated. Do not edit!


(when (boundp 'perception_pkg::HumanLandmarkPosition)
  (if (not (find-package "PERCEPTION_PKG"))
    (make-package "PERCEPTION_PKG"))
  (shadow 'HumanLandmarkPosition (find-package "PERCEPTION_PKG")))
(unless (find-package "PERCEPTION_PKG::HUMANLANDMARKPOSITION")
  (make-package "PERCEPTION_PKG::HUMANLANDMARKPOSITION"))

(in-package "ROS")
;;//! \htmlinclude HumanLandmarkPosition.msg.html
(if (not (find-package "STD_MSGS"))
  (ros::roseus-add-msgs "std_msgs"))


(defclass perception_pkg::HumanLandmarkPosition
  :super ros::object
  :slots (_header _label_landmark _index_landmark _x_pos _y_pos _z_pos ))

(defmethod perception_pkg::HumanLandmarkPosition
  (:init
   (&key
    ((:header __header) (instance std_msgs::Header :init))
    ((:label_landmark __label_landmark) "")
    ((:index_landmark __index_landmark) 0)
    ((:x_pos __x_pos) 0.0)
    ((:y_pos __y_pos) 0.0)
    ((:z_pos __z_pos) 0.0)
    )
   (send-super :init)
   (setq _header __header)
   (setq _label_landmark (string __label_landmark))
   (setq _index_landmark (round __index_landmark))
   (setq _x_pos (float __x_pos))
   (setq _y_pos (float __y_pos))
   (setq _z_pos (float __z_pos))
   self)
  (:header
   (&rest __header)
   (if (keywordp (car __header))
       (send* _header __header)
     (progn
       (if __header (setq _header (car __header)))
       _header)))
  (:label_landmark
   (&optional __label_landmark)
   (if __label_landmark (setq _label_landmark __label_landmark)) _label_landmark)
  (:index_landmark
   (&optional __index_landmark)
   (if __index_landmark (setq _index_landmark __index_landmark)) _index_landmark)
  (:x_pos
   (&optional __x_pos)
   (if __x_pos (setq _x_pos __x_pos)) _x_pos)
  (:y_pos
   (&optional __y_pos)
   (if __y_pos (setq _y_pos __y_pos)) _y_pos)
  (:z_pos
   (&optional __z_pos)
   (if __z_pos (setq _z_pos __z_pos)) _z_pos)
  (:serialization-length
   ()
   (+
    ;; std_msgs/Header _header
    (send _header :serialization-length)
    ;; string _label_landmark
    4 (length _label_landmark)
    ;; int32 _index_landmark
    4
    ;; float32 _x_pos
    4
    ;; float32 _y_pos
    4
    ;; float32 _z_pos
    4
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; std_msgs/Header _header
       (send _header :serialize s)
     ;; string _label_landmark
       (write-long (length _label_landmark) s) (princ _label_landmark s)
     ;; int32 _index_landmark
       (write-long _index_landmark s)
     ;; float32 _x_pos
       (sys::poke _x_pos (send s :buffer) (send s :count) :float) (incf (stream-count s) 4)
     ;; float32 _y_pos
       (sys::poke _y_pos (send s :buffer) (send s :count) :float) (incf (stream-count s) 4)
     ;; float32 _z_pos
       (sys::poke _z_pos (send s :buffer) (send s :count) :float) (incf (stream-count s) 4)
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; std_msgs/Header _header
     (send _header :deserialize buf ptr-) (incf ptr- (send _header :serialization-length))
   ;; string _label_landmark
     (let (n) (setq n (sys::peek buf ptr- :integer)) (incf ptr- 4) (setq _label_landmark (subseq buf ptr- (+ ptr- n))) (incf ptr- n))
   ;; int32 _index_landmark
     (setq _index_landmark (sys::peek buf ptr- :integer)) (incf ptr- 4)
   ;; float32 _x_pos
     (setq _x_pos (sys::peek buf ptr- :float)) (incf ptr- 4)
   ;; float32 _y_pos
     (setq _y_pos (sys::peek buf ptr- :float)) (incf ptr- 4)
   ;; float32 _z_pos
     (setq _z_pos (sys::peek buf ptr- :float)) (incf ptr- 4)
   ;;
   self)
  )

(setf (get perception_pkg::HumanLandmarkPosition :md5sum-) "0a115d72fea0b010430d9149928c878e")
(setf (get perception_pkg::HumanLandmarkPosition :datatype-) "perception_pkg/HumanLandmarkPosition")
(setf (get perception_pkg::HumanLandmarkPosition :definition-)
      "std_msgs/Header header
string label_landmark
int32 index_landmark

float32 x_pos
float32 y_pos
float32 z_pos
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

")



(provide :perception_pkg/HumanLandmarkPosition "0a115d72fea0b010430d9149928c878e")


