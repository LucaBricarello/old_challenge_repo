
(cl:in-package :asdf)

(defsystem "perception_pkg-srv"
  :depends-on (:roslisp-msg-protocol :roslisp-utils :geometry_msgs-msg
)
  :components ((:file "_package")
    (:file "GetGraspPose" :depends-on ("_package_GetGraspPose"))
    (:file "_package_GetGraspPose" :depends-on ("_package"))
    (:file "GetTablePlane" :depends-on ("_package_GetTablePlane"))
    (:file "_package_GetTablePlane" :depends-on ("_package"))
  ))