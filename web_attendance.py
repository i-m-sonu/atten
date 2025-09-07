from flask import Flask, render_template, request, jsonify, Response
import cv2
import face_recognition
import numpy as np
import pandas as pd
import os
import json
from datetime import datetime
import base64
import threading
import time

app = Flask(__name__)

class WebAttendanceSystem:
    def __init__(self):
        self.cap = None
        self.known_faces = []
        self.known_names = []
        self.running = False
        self.current_frame = None
        self.load_data()
        
    def load_data(self):
        """Load student data"""
        if os.path.exists("students.json"):
            try:
                with open("students.json", 'r') as f:
                    data = json.load(f)
                    for student in data:
                        self.known_faces.append(np.array(student['encoding']))
                        self.known_names.append(student['name'])
                print(f"Loaded {len(self.known_names)} students")
            except:
                pass
    
    def save_data(self):
        """Save student data"""
        data = []
        for i in range(len(self.known_names)):
            data.append({
                'name': self.known_names[i],
                'encoding': self.known_faces[i].tolist()
            })
        with open("students.json", 'w') as f:
            json.dump(data, f)
    
    def start_camera(self):
        """Start camera capture"""
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            return False
        self.running = True
        return True
    
    def stop_camera(self):
        """Stop camera capture"""
        self.running = False
        if self.cap:
            self.cap.release()
    
    def get_frame(self):
        """Get processed frame with face recognition"""
        if not self.cap or not self.running:
            return None
            
        ret, frame = self.cap.read()
        if not ret:
            return None
        
        # Flip frame
        frame = cv2.flip(frame, 1)
        
        # Process faces
        frame = self.process_faces(frame)
        
        # Convert to JPEG
        _, buffer = cv2.imencode('.jpg', frame)
        frame_data = base64.b64encode(buffer).decode('utf-8')
        
        return frame_data
    
    def process_faces(self, frame):
        """Process faces in frame"""
        try:
            # Find faces
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            self.current_encodings = face_encodings
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Scale back up
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                # Check if known face
                name = "Unknown"
                color = (0, 0, 255)  # Red
                
                if self.known_faces:
                    matches = face_recognition.compare_faces(self.known_faces, face_encoding)
                    if True in matches:
                        match_index = matches.index(True)
                        name = self.known_names[match_index]
                        color = (0, 255, 0)  # Green
                        
                        # Mark attendance
                        self.mark_attendance(name)
                
                # Draw rectangle and name
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 30), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, name, (left + 5, bottom - 5), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
        except:
            pass
        
        return frame
    
    def mark_attendance(self, name):
        """Mark attendance"""
        try:
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            
            # Read or create attendance file
            try:
                df = pd.read_csv("attendance.csv")
            except:
                df = pd.DataFrame(columns=['Name', 'Date', 'Time'])
            
            # Check if already marked today
            today_records = df[(df['Name'] == name) & (df['Date'] == date_str)]
            
            if today_records.empty:
                # New attendance
                new_record = pd.DataFrame({'Name': [name], 'Date': [date_str], 'Time': [time_str]})
                df = pd.concat([df, new_record], ignore_index=True)
                df.to_csv("attendance.csv", index=False)
                print(f"Attendance marked: {name}")
            else:
                # Update time
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv("attendance.csv", index=False)
                print(f"Updated: {name}")
        except:
            pass
    
    def add_student(self, name):
        """Add new student"""
        if not hasattr(self, 'current_encodings') or not self.current_encodings:
            return False, "No face detected"
        
        # Add to database
        self.known_faces.append(self.current_encodings[0])
        self.known_names.append(name)
        self.save_data()
        
        return True, f"Added student: {name}"

# Initialize system
attendance_system = WebAttendanceSystem()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start_camera', methods=['POST'])
def start_camera():
    if attendance_system.start_camera():
        return jsonify({'success': True, 'message': 'Camera started'})
    else:
        return jsonify({'success': False, 'message': 'Failed to start camera'})

@app.route('/stop_camera', methods=['POST'])
def stop_camera():
    attendance_system.stop_camera()
    return jsonify({'success': True, 'message': 'Camera stopped'})

@app.route('/video_feed')
def video_feed():
    def generate():
        while attendance_system.running:
            frame_data = attendance_system.get_frame()
            if frame_data:
                yield f"data:image/jpeg;base64,{frame_data}\n\n"
            time.sleep(0.1)
    
    return Response(generate(), mimetype='text/plain')

@app.route('/add_student', methods=['POST'])
def add_student():
    name = request.json.get('name')
    if not name:
        return jsonify({'success': False, 'message': 'Name required'})
    
    success, message = attendance_system.add_student(name)
    return jsonify({'success': success, 'message': message})

@app.route('/get_attendance')
def get_attendance():
    try:
        df = pd.read_csv("attendance.csv")
        records = df.to_dict('records')
        return jsonify({'success': True, 'records': records})
    except:
        return jsonify({'success': True, 'records': []})

@app.route('/get_students')
def get_students():
    return jsonify({'students': attendance_system.known_names})

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
