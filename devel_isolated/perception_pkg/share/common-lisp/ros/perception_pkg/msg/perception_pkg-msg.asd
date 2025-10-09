
(cl:in-package :asdf)

(defsystem "perception_pkg-msg"
  :depends-on (:roslisp-msg-protocol :roslisp-utils :std_msgs-msg
)
  :components ((:file "_package")
    (:file "HumanLandmarkPosition" :depends-on ("_package_HumanLandmarkPosition"))
    (:file "_package_HumanLandmarkPosition" :depends-on ("_package"))
  ))