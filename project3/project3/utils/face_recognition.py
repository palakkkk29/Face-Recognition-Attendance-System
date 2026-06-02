"""
Face Recognition System using OpenCV and face_recognition
"""

import cv2
import face_recognition
import numpy as np
import pickle
import os
from pathlib import Path

class FaceRecognitionSystem:
    def __init__(self):
        self.known_faces = []
        self.known_names = []
        self.known_ids = []
        self.model_file = "data/models/face_encodings.pkl"
        self.load_model()
    
    def detect_faces(self, frame):
        """Detect faces in frame"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb_frame, model="hog")
        return face_locations
    
    def train_model(self, student_id, student_name, face_images):
        """Train model with student's face images"""
        encodings = []
        
        for img in face_images:
            if img.size == 0:
                continue
            
            # Resize for faster processing
            img_small = cv2.resize(img, (0, 0), fx=0.5, fy=0.5)
            rgb_img = cv2.cvtColor(img_small, cv2.COLOR_BGR2RGB)
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(rgb_img)
            
            if face_encodings:
                encodings.append(face_encodings[0])
        
        if not encodings:
            raise ValueError("No valid face encodings found")
        
        # Average the encodings for better accuracy
        avg_encoding = np.mean(encodings, axis=0)
        
        # Add to known faces
        self.known_faces.append(avg_encoding)
        self.known_names.append(student_name)
        self.known_ids.append(student_id)
        
        # Save model
        self.save_model()
    
    def recognize_face(self, frame):
        """Recognize face in frame"""
        if not self.known_faces:
            return None
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Resize for faster processing
        small_frame = cv2.resize(rgb_frame, (0, 0), fx=0.25, fy=0.25)
        
        face_locations = face_recognition.face_locations(small_frame, model="hog")
        
        if not face_locations:
            return None
        
        face_encodings = face_recognition.face_encodings(small_frame, face_locations)
        
        if not face_encodings:
            return None
        
        # Check first face only
        face_encoding = face_encodings[0]
        
        # Compare with known faces
        matches = face_recognition.compare_faces(self.known_faces, face_encoding, tolerance=0.6)
        face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
        
        if len(face_distances) == 0:
            return None
        
        best_match_index = np.argmin(face_distances)
        
        if matches[best_match_index]:
            confidence = 1 - face_distances[best_match_index]
            return (
                self.known_ids[best_match_index],
                self.known_names[best_match_index],
                confidence
            )
        
        return None
    
    def save_model(self):
        """Save trained model"""
        Path("data/models").mkdir(parents=True, exist_ok=True)
        
        data = {
            'encodings': self.known_faces,
            'names': self.known_names,
            'ids': self.known_ids
        }
        
        with open(self.model_file, 'wb') as f:
            pickle.dump(data, f)
    
    def load_model(self):
        """Load trained model"""
        if os.path.exists(self.model_file):
            try:
                with open(self.model_file, 'rb') as f:
                    data = pickle.load(f)
                    self.known_faces = data['encodings']
                    self.known_names = data['names']
                    self.known_ids = data['ids']
            except:
                # If loading fails, start fresh
                self.known_faces = []
                self.known_names = []
                self.known_ids = []