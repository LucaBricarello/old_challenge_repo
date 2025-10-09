;; Auto-generated. Do not edit!


(when (boundp 'perception_pkg::GetTablePlane)
  (if (not (find-package "PERCEPTION_PKG"))
    (make-package "PERCEPTION_PKG"))
  (shadow 'GetTablePlane (find-package "PERCEPTION_PKG")))
(unless (find-package "PERCEPTION_PKG::GETTABLEPLANE")
  (make-package "PERCEPTION_PKG::GETTABLEPLANE"))
(unless (find-package "PERCEPTION_PKG::GETTABLEPLANEREQUEST")
  (make-package "PERCEPTION_PKG::GETTABLEPLANEREQUEST"))
(unless (find-package "PERCEPTION_PKG::GETTABLEPLANERESPONSE")
  (make-package "PERCEPTION_PKG::GETTABLEPLANERESPONSE"))

(in-package "ROS")



(if (not (find-package "GEOMETRY_MSGS"))
  (ros::roseus-add-msgs "geometry_msgs"))


(defclass perception_pkg::GetTablePlaneRequest
  :super ros::object
  :slots ())

(defmethod perception_pkg::GetTablePlaneRequest
  (:init
   (&key
    )
   (send-super :init)
   self)
  (:serialization-length
   ()
   (+
    0
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;;
   self)
  )

(defclass perception_pkg::GetTablePlaneResponse
  :super ros::object
  :slots (_normal _d _table_center ))

(defmethod perception_pkg::GetTablePlaneResponse
  (:init
   (&key
    ((:normal __normal) (instance geometry_msgs::Vector3 :init))
    ((:d __d) 0.0)
    ((:table_center __table_center) (instance geometry_msgs::Vector3 :init))
    )
   (send-super :init)
   (setq _normal __normal)
   (setq _d (float __d))
   (setq _table_center __table_center)
   self)
  (:normal
   (&rest __normal)
   (if (keywordp (car __normal))
       (send* _normal __normal)
     (progn
       (if __normal (setq _normal (car __normal)))
       _normal)))
  (:d
   (&optional __d)
   (if __d (setq _d __d)) _d)
  (:table_center
   (&rest __table_center)
   (if (keywordp (car __table_center))
       (send* _table_center __table_center)
     (progn
       (if __table_center (setq _table_center (car __table_center)))
       _table_center)))
  (:serialization-length
   ()
   (+
    ;; geometry_msgs/Vector3 _normal
    (send _normal :serialization-length)
    ;; float64 _d
    8
    ;; geometry_msgs/Vector3 _table_center
    (send _table_center :serialization-length)
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; geometry_msgs/Vector3 _normal
       (send _normal :serialize s)
     ;; float64 _d
       (sys::poke _d (send s :buffer) (send s :count) :double) (incf (stream-count s) 8)
     ;; geometry_msgs/Vector3 _table_center
       (send _table_center :serialize s)
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; geometry_msgs/Vector3 _normal
     (send _normal :deserialize buf ptr-) (incf ptr- (send _normal :serialization-length))
   ;; float64 _d
     (setq _d (sys::peek buf ptr- :double)) (incf ptr- 8)
   ;; geometry_msgs/Vector3 _table_center
     (send _table_center :deserialize buf ptr-) (incf ptr- (send _table_center :serialization-length))
   ;;
   self)
  )

(defclass perception_pkg::GetTablePlane
  :super ros::object
  :slots ())

(setf (get perception_pkg::GetTablePlane :md5sum-) "6ac89e5c868fc3afc29ffeac5742fe93")
(setf (get perception_pkg::GetTablePlane :datatype-) "perception_pkg/GetTablePlane")
(setf (get perception_pkg::GetTablePlane :request) perception_pkg::GetTablePlaneRequest)
(setf (get perception_pkg::GetTablePlane :response) perception_pkg::GetTablePlaneResponse)

(defmethod perception_pkg::GetTablePlaneRequest
  (:response () (instance perception_pkg::GetTablePlaneResponse :init)))

(setf (get perception_pkg::GetTablePlaneRequest :md5sum-) "6ac89e5c868fc3afc29ffeac5742fe93")
(setf (get perception_pkg::GetTablePlaneRequest :datatype-) "perception_pkg/GetTablePlaneRequest")
(setf (get perception_pkg::GetTablePlaneRequest :definition-)
      "# richiesta vuota

---

# risposta

geometry_msgs/Vector3 normal
float64 d
geometry_msgs/Vector3 table_center


================================================================================
MSG: geometry_msgs/Vector3
# This represents a vector in free space. 
# It is only meant to represent a direction. Therefore, it does not
# make sense to apply a translation to it (e.g., when applying a 
# generic rigid transformation to a Vector3, tf2 will only apply the
# rotation). If you want your data to be translatable too, use the
# geometry_msgs/Point message instead.

float64 x
float64 y
")

(setf (get perception_pkg::GetTablePlaneResponse :md5sum-) "6ac89e5c868fc3afc29ffeac5742fe93")
(setf (get perception_pkg::GetTablePlaneResponse :datatype-) "perception_pkg/GetTablePlaneResponse")
(setf (get perception_pkg::GetTablePlaneResponse :definition-)
      "# richiesta vuota

---

# risposta

geometry_msgs/Vector3 normal
float64 d
geometry_msgs/Vector3 table_center


================================================================================
MSG: geometry_msgs/Vector3
# This represents a vector in free space. 
# It is only meant to represent a direction. Therefore, it does not
# make sense to apply a translation to it (e.g., when applying a 
# generic rigid transformation to a Vector3, tf2 will only apply the
# rotation). If you want your data to be translatable too, use the
# geometry_msgs/Point message instead.

float64 x
float64 y
")



(provide :perception_pkg/GetTablePlane "6ac89e5c868fc3afc29ffeac5742fe93")


