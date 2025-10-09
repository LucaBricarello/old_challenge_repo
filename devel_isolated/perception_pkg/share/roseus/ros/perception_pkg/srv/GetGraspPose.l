;; Auto-generated. Do not edit!


(when (boundp 'perception_pkg::GetGraspPose)
  (if (not (find-package "PERCEPTION_PKG"))
    (make-package "PERCEPTION_PKG"))
  (shadow 'GetGraspPose (find-package "PERCEPTION_PKG")))
(unless (find-package "PERCEPTION_PKG::GETGRASPPOSE")
  (make-package "PERCEPTION_PKG::GETGRASPPOSE"))
(unless (find-package "PERCEPTION_PKG::GETGRASPPOSEREQUEST")
  (make-package "PERCEPTION_PKG::GETGRASPPOSEREQUEST"))
(unless (find-package "PERCEPTION_PKG::GETGRASPPOSERESPONSE")
  (make-package "PERCEPTION_PKG::GETGRASPPOSERESPONSE"))

(in-package "ROS")



(if (not (find-package "GEOMETRY_MSGS"))
  (ros::roseus-add-msgs "geometry_msgs"))


(defclass perception_pkg::GetGraspPoseRequest
  :super ros::object
  :slots (_selected_tool ))

(defmethod perception_pkg::GetGraspPoseRequest
  (:init
   (&key
    ((:selected_tool __selected_tool) "")
    )
   (send-super :init)
   (setq _selected_tool (string __selected_tool))
   self)
  (:selected_tool
   (&optional __selected_tool)
   (if __selected_tool (setq _selected_tool __selected_tool)) _selected_tool)
  (:serialization-length
   ()
   (+
    ;; string _selected_tool
    4 (length _selected_tool)
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; string _selected_tool
       (write-long (length _selected_tool) s) (princ _selected_tool s)
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; string _selected_tool
     (let (n) (setq n (sys::peek buf ptr- :integer)) (incf ptr- 4) (setq _selected_tool (subseq buf ptr- (+ ptr- n))) (incf ptr- n))
   ;;
   self)
  )

(defclass perception_pkg::GetGraspPoseResponse
  :super ros::object
  :slots (_pose _success _message ))

(defmethod perception_pkg::GetGraspPoseResponse
  (:init
   (&key
    ((:pose __pose) (instance geometry_msgs::PoseStamped :init))
    ((:success __success) nil)
    ((:message __message) "")
    )
   (send-super :init)
   (setq _pose __pose)
   (setq _success __success)
   (setq _message (string __message))
   self)
  (:pose
   (&rest __pose)
   (if (keywordp (car __pose))
       (send* _pose __pose)
     (progn
       (if __pose (setq _pose (car __pose)))
       _pose)))
  (:success
   (&optional (__success :null))
   (if (not (eq __success :null)) (setq _success __success)) _success)
  (:message
   (&optional __message)
   (if __message (setq _message __message)) _message)
  (:serialization-length
   ()
   (+
    ;; geometry_msgs/PoseStamped _pose
    (send _pose :serialization-length)
    ;; bool _success
    1
    ;; string _message
    4 (length _message)
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; geometry_msgs/PoseStamped _pose
       (send _pose :serialize s)
     ;; bool _success
       (if _success (write-byte -1 s) (write-byte 0 s))
     ;; string _message
       (write-long (length _message) s) (princ _message s)
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; geometry_msgs/PoseStamped _pose
     (send _pose :deserialize buf ptr-) (incf ptr- (send _pose :serialization-length))
   ;; bool _success
     (setq _success (not (= 0 (sys::peek buf ptr- :char)))) (incf ptr- 1)
   ;; string _message
     (let (n) (setq n (sys::peek buf ptr- :integer)) (incf ptr- 4) (setq _message (subseq buf ptr- (+ ptr- n))) (incf ptr- n))
   ;;
   self)
  )

(defclass perception_pkg::GetGraspPose
  :super ros::object
  :slots ())

(setf (get perception_pkg::GetGraspPose :md5sum-) "a9d5fb8ce6dceba07ea020e84324f10b")
(setf (get perception_pkg::GetGraspPose :datatype-) "perception_pkg/GetGraspPose")
(setf (get perception_pkg::GetGraspPose :request) perception_pkg::GetGraspPoseRequest)
(setf (get perception_pkg::GetGraspPose :response) perception_pkg::GetGraspPoseResponse)

(defmethod perception_pkg::GetGraspPoseRequest
  (:response () (instance perception_pkg::GetGraspPoseResponse :init)))

(setf (get perception_pkg::GetGraspPoseRequest :md5sum-) "a9d5fb8ce6dceba07ea020e84324f10b")
(setf (get perception_pkg::GetGraspPoseRequest :datatype-) "perception_pkg/GetGraspPoseRequest")
(setf (get perception_pkg::GetGraspPoseRequest :definition-)
      "# request
string selected_tool
---
# responde
geometry_msgs/PoseStamped pose
bool success
string message


================================================================================
MSG: geometry_msgs/PoseStamped
# A Pose with reference coordinate frame and timestamp
Header header
Pose pose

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
MSG: geometry_msgs/Pose
# A representation of pose in free space, composed of position and orientation. 
Point position
Quaternion orientation

================================================================================
MSG: geometry_msgs/Point
# This contains the position of a point in free space
float64 x
float64 y
float64 z

================================================================================
MSG: geometry_msgs/Quaternion
# This represents an orientation in free space in quaternion form.

float64 x
float64 y
float64 z
float64 w
")

(setf (get perception_pkg::GetGraspPoseResponse :md5sum-) "a9d5fb8ce6dceba07ea020e84324f10b")
(setf (get perception_pkg::GetGraspPoseResponse :datatype-) "perception_pkg/GetGraspPoseResponse")
(setf (get perception_pkg::GetGraspPoseResponse :definition-)
      "# request
string selected_tool
---
# responde
geometry_msgs/PoseStamped pose
bool success
string message


================================================================================
MSG: geometry_msgs/PoseStamped
# A Pose with reference coordinate frame and timestamp
Header header
Pose pose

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
MSG: geometry_msgs/Pose
# A representation of pose in free space, composed of position and orientation. 
Point position
Quaternion orientation

================================================================================
MSG: geometry_msgs/Point
# This contains the position of a point in free space
float64 x
float64 y
float64 z

================================================================================
MSG: geometry_msgs/Quaternion
# This represents an orientation in free space in quaternion form.

float64 x
float64 y
float64 z
float64 w
")



(provide :perception_pkg/GetGraspPose "a9d5fb8ce6dceba07ea020e84324f10b")


