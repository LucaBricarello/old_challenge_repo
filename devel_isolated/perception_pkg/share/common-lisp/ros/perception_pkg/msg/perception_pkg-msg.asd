
(cl:in-package :asdf)

(defsystem "perception_pkg-msg"
  :depends-on (:roslisp-msg-protocol :roslisp-utils :geometry_msgs-msg
               :sensor_msgs-msg
               :std_msgs-msg
)
  :components ((:file "_package")
    (:file "DetectedObject" :depends-on ("_package_DetectedObject"))
    (:file "_package_DetectedObject" :depends-on ("_package"))
    (:file "DetectedObjects" :depends-on ("_package_DetectedObjects"))
    (:file "_package_DetectedObjects" :depends-on ("_package"))
    (:file "HumanLandmarkPose" :depends-on ("_package_HumanLandmarkPose"))
    (:file "_package_HumanLandmarkPose" :depends-on ("_package"))
    (:file "HumanLandmarkPosition" :depends-on ("_package_HumanLandmarkPosition"))
    (:file "_package_HumanLandmarkPosition" :depends-on ("_package"))
  ))