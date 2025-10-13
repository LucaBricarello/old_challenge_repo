#!/usr/bin/env python3
import rospy
from perception_pkg.msg import HumanLandmarkPosition
from perception_pkg.msg import HumanLandmarkPose
from perception_pkg.msg import DetectedObjects
import yaml
import os

class SemanticSLAM:
    def __init__(self):
        rospy.init_node("semantic_slam_node", anonymous=True)
        self.script_dir = os.path.dirname(os.path.realpath(__file__))
        self.epsilon = 2
        self.filepath = os.path.join(self.script_dir, "semantic_map.yaml")
        rospy.set_param("/map_file", self.filepath)
        # Dizionari indicizzati -> permettono aggiornamenti
        self.landmarks = {}   # key: index_landmark
        self.objects = {}     # key: object_id (o class se non hai un id univoco)
        # Subscriber ai landmark (già trasformati nel frame base)
        rospy.Subscriber("/mediapipe/landmark/position",HumanLandmarkPosition,self.landmark_callback,queue_size=50)
        rospy.Subscriber("/mediapipe/pose",HumanLandmarkPose,self.palm_callback,queue_size=10)
        # Subscriber agli oggetti segmentati
        rospy.Subscriber("detected_objects", DetectedObjects,self.object_callback,queue_size=10)
        # Timer per salvare periodicamente la mappa
        self.save_period = rospy.get_param("~save_period", 0.5)  # sec
        rospy.Timer(rospy.Duration(self.save_period), self.save_map)

        rospy.loginfo("Semantic SLAM node started!")

    def palm_callback(self, msg):
        index = msg.position.label_landmark
        
        if index in self.landmarks:
            # aggiorna solo se si sposta più di EPSILON
            self.landmarks[index] = {
                # "header": msg.position.point.header,
                "id": msg.position.index_landmark,
                "label": msg.position.label_landmark,
                "pos_center": {
                    "x": msg.position.point.point.x,
                    "y": msg.position.point.point.y,
                    "z": msg.position.point.point.z
                },
                "pos_norm":{
                    "x":msg.plane_norm.x,
                    "y":msg.plane_norm.y,
                    "z":msg.plane_norm.z
                }
                
            }

        else:
             # aggiorna solo se si sposta più di EPSILON
            self.landmarks[index] = {
                # "header": msg.position.point.header,
                "id": msg.position.index_landmark,
                "label": msg.position.label_landmark,
                "pos_center": {
                    "x": msg.position.point.point.x,
                    "y": msg.position.point.point.y,
                    "z": msg.position.point.point.z
                },
                "pos_norm":{
                    "x":msg.plane_norm.x,
                    "y":msg.plane_norm.y,
                    "z":msg.plane_norm.z
                }
                
            }
        
        
        
        
    def landmark_callback(self, msg):
        """Aggiorna o inserisce landmark umano solo se si sposta più di EPSILON"""
        index = msg.label_landmark

        if index in self.landmarks:
 
            # aggiorna solo se si sposta più di EPSILON
            self.landmarks[index] = {
                # "header": msg.point.header,
                "id": msg.index_landmark,
                "label": msg.label_landmark,
                "pos_center": {
                    "x": msg.point.point.x,
                    "y": msg.point.point.y,
                    "z": msg.point.point.z
                }
            }
               
        else:
            # nuovo landmark
            self.landmarks[index] = {
                # "header": msg.point.header,
                "id": msg.index_landmark,
                "label": msg.label_landmark,
                "pos_center": {
                    "x": msg.point.point.x,
                    "y": msg.point.point.y,
                    "z": msg.point.point.z
                }
            }
    def object_callback(self, msg):
        """Aggiorna o inserisce oggetto segmentato"""
        total_obects = msg.objects
        for  object in total_obects :
            index_class = object.label
            print(self.objects)
            if index_class in self.objects:
                
                # tool position is  changed too much in time 
                self.objects[index_class] = {
                    "class": object.label,
                    "id": object.index_cls,
                    "confidence": object.confidence,
                    "pos_centroid_x":{
                        "x" : object.position.point.x,
                        "y": object.position.point.y,
                        "z": object.position.point.z        
                    }
                }

                # else:
                #     rospy.logdebug(f"[SLAM] Landmark {msg.label_landmark} ignorato (spostamento {dist:.3f} m)")
            else:
                self.objects[index_class] = {
                    "class": object.label,
                    "id": object.index_cls,
                    "confidence": object.confidence,
                    "pos_centroid_x":{
                        "x" : object.position.point.x,
                        "y": object.position.point.y,
                        "z": object.position.point.z        
                    }
                }
                
        
        # rospy.loginfo(f"[SLAM] Oggetto aggiornato: {msg.object_class} (ID {msg.object_id})")

    def save_map(self, event):
        """Salva la mappa su file YAML"""
        map_data = {
            "landmarks": self.landmarks,
            "objects": self.objects
        }
        
        temp_path = self.filepath + ".tmp"
        try:
            with open(temp_path, "w") as f:
                yaml.dump(map_data, f, default_flow_style=False)
            os.replace(temp_path, self.filepath)  # sostituisce in modo atomico
            rospy.loginfo(f"[SLAM] Mappa salvata in {self.filepath}")
        except Exception as e:
            rospy.logwarn(f"Errore salvataggio mappa: {e}")
        

if __name__ == "__main__":
    node = SemanticSLAM()
    rospy.spin()
