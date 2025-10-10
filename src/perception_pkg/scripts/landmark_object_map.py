#!/usr/bin/env python3
import rospy
from perception_pkg.msg import HumanLandmarkPosition
from perception_pkg.msg import DetectedObjects
import yaml
import math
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
        self.update_flag = True
        # Subscriber ai landmark (già trasformati nel frame base)
        rospy.Subscriber("/base_frame/human_landmark_posion",HumanLandmarkPosition,self.landmark_callback,queue_size=10)

        # Subscriber agli oggetti segmentati
        rospy.Subscriber("/segmentation/objects", DetectedObjects,self.object_callback,queue_size=10)

        # Timer per salvare periodicamente la mappa
        self.save_period = rospy.get_param("~save_period", 10.0)  # sec
        rospy.Timer(rospy.Duration(self.save_period), self.save_map)

        rospy.loginfo("Semantic SLAM node started!")

    def landmark_callback(self, msg):
        """Aggiorna o inserisce landmark umano solo se si sposta più di EPSILON"""
        index = msg.index_landmark
        new_pos = (msg.x_pos, msg.y_pos, msg.z_pos)

        if index in self.landmarks:
            old_pos = (
                self.landmarks[index]["x"],
                self.landmarks[index]["y"],
                self.landmarks[index]["z"]
            )
            dist = math.dist(old_pos, new_pos)
            if dist > self.epsilon:
                # aggiorna solo se si sposta più di EPSILON
                self.landmarks[index] = {
                    "header": msg.point.header,
                    "id": msg.index_landmark,
                    "label": msg.label_landmark,
                    "x": msg.point.point.x_pos,
                    "y": msg.point.point.y_pos,
                    "z": msg.point.point.z_pos
                }
                self.update_flag = True
                rospy.loginfo(f"[SLAM] Landmark {msg.label_landmark} aggiornato (da {old_pos[0]:.3f},{old_pos[1]:.3f},{old_pos[2]:.3f}) a ({new_pos[0]:.3f},{new_pos[1]:.3f},{new_pos[2]:.3f}): spostato {dist:.3f} m)")
            else:
                rospy.logdebug(f"[SLAM] Landmark {msg.label_landmark} ignorato (spostamento {dist:.3f} m)")
        else:
            # nuovo landmark
            self.landmarks[index] = {
                "header": msg.point.header,
                "id": msg.index_landmark,
                "label": msg.label_landmark,
                "x": msg.point.point.x_pos,
                "y": msg.point.point.y_pos,
                "z": msg.point.point.z_pos
            }
    def object_callback(self, msg):
        """Aggiorna o inserisce oggetto segmentato"""
        stamp = msg.header.stamp
        total_obects = msg.objects
        for  object in total_obects :
            index_class = object.index_cls
            new_pos = object.position.point
            if object in self.objects:
                old_position = (
                    self.objects[index_class]["pos_centroid_x"],
                    self.objects[index_class]["pos_centroid_y"],
                    self.objects[index_class]["pos_centroid_z"]
                                )
                dist = math.dist(old_position,new_pos)
                
                # tool position is  changed too much in time 
                if dist > self.epsilon: 
                   self.objects[index_class] = {
                    "class": object.label,
                    "confidence": object.confidence,
                    "pos_centroid_x" : object.position.point.x,
                    "pos_centroid_y": object.position.point.y,
                    "pos_centroid_z": object.position.point.z        
                }
                # else:
                #     rospy.logdebug(f"[SLAM] Landmark {msg.label_landmark} ignorato (spostamento {dist:.3f} m)")
            else:
                self.objects[index_class] = {
                    "class": object.label,
                    "confidence": object.confidence,
                    "pos_centroid_x" : object.position.point.x,
                    "pos_centroid_y": object.position.point.y,
                    "pos_centroid_z": object.position.point.z   
                }
                
        
        # rospy.loginfo(f"[SLAM] Oggetto aggiornato: {msg.object_class} (ID {msg.object_id})")

    def save_map(self, event):
        """Salva la mappa su file YAML"""
        map_data = {
            "landmarks": self.landmarks,
            "objects": self.objects
        }
        
        if self.update_flag == True:
            try:
                with open(self.filepath, "w") as f:
                    yaml.dump(map_data, f, default_flow_style=False)
                rospy.loginfo(f"[SLAM] Mappa salvata in {self.filepath}")
            except Exception as e:
                rospy.logwarn(f"Errore salvataggio mappa: {e}")
            self.update_flag = False

if __name__ == "__main__":
    node = SemanticSLAM()
    rospy.spin()
