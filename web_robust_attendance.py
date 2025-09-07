from flask import Flask, render_template, request, jsonify, Response
import cv2
import face_recognition
import numpy as np
import pandas as pd
import json
import os
from datetime import datetime
import time

app = Flask(__name__)

class WebAttendanceSystem:
    def __init__(self):
        self.known_faces = []
        self.known_names = []
        self.known_rolls = []
        self.students_file = "students.json"
        self.attendance_file = "attendance.csv"
        self.cap = None
        self.running = False
        self.last_attendance = {}
        self.current_encodings = []
        
        self.load_data()
        print("🌐 Web attendance system initialized")
        
    def load_data(self):
        """Load student data"""
        try:
            if os.path.exists(self.students_file):
                with open(self.students_file, 'r') as f:
                    data = json.load(f)
                    for student in data:
                        self.known_faces.append(np.array(student['encoding']))
                        self.known_names.append(student['name'])
                        self.known_rolls.append(student.get('roll', ''))
                print(f"✅ Loaded {len(self.known_names)} students")
            else:
                print("📝 No students found - ready to enroll")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            self.known_faces = []
            self.known_names = []
            self.known_rolls = []
    
    def save_data(self):
        """Save student data"""
        try:
            data = []
            for i in range(len(self.known_names)):
                data.append({
                    'name': self.known_names[i],
                    'roll': self.known_rolls[i],
                    'encoding': self.known_faces[i].tolist()
                })
            with open(self.students_file, 'w') as f:
                json.dump(data, f)
            print(f"💾 Saved {len(self.known_names)} students")
            return True
        except Exception as e:
            print(f"❌ Error saving data: {e}")
            return False
    
    def start_camera(self):
        """Start camera with error handling"""
        try:
            if self.cap is not None:
                self.cap.release()
            
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                return False, "Cannot access camera"
            
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            self.running = True
            print("📹 Camera started")
            return True, "Camera started successfully"
            
        except Exception as e:
            print(f"❌ Camera error: {e}")
            self.running = False
            return False, f"Camera error: {e}"
    
    def stop_camera(self):
        """Stop camera"""
        try:
            self.running = False
            if self.cap:
                self.cap.release()
            print("⏹️ Camera stopped")
            return True, "Camera stopped"
        except Exception as e:
            print(f"❌ Error stopping camera: {e}")
            return False, f"Error stopping camera: {e}"
    
    def process_faces(self, frame):
        """Process faces with robust error handling"""
        try:
            # Resize for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Find faces
            face_locations = face_recognition.face_locations(rgb_frame, number_of_times_to_upsample=1)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            # Store current encodings for enrollment
            self.current_encodings = face_encodings
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Scale back up
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                name = "UNKNOWN"
                color = (0, 0, 255)  # Red for unknown
                confidence = 0
                is_known = False
                
                if self.known_faces:
                    # Compare with known faces
                    face_distances = face_recognition.face_distance(self.known_faces, face_encoding)
                    best_match_index = np.argmin(face_distances)
                    
                    if face_distances[best_match_index] < 0.6:  # Threshold for recognition
                        name = self.known_names[best_match_index]
                        color = (0, 255, 0)  # Green for known
                        confidence = 1 - face_distances[best_match_index]
                        is_known = True
                        
                        # Mark attendance
                        self.mark_attendance(name)
                
                # Draw rectangle with thicker border for unknown faces
                border_thickness = 3 if not is_known else 2
                cv2.rectangle(frame, (left, top), (right, bottom), color, border_thickness)
                
                # Draw filled rectangle for text background
                text_height = 40 if not is_known else 35
                cv2.rectangle(frame, (left, bottom - text_height), (right, bottom), color, cv2.FILLED)
                
                # Add name with larger font for unknown faces
                font = cv2.FONT_HERSHEY_DUPLEX
                font_scale = 0.7 if not is_known else 0.6
                cv2.putText(frame, name, (left + 6, bottom - 8), font, font_scale, (255, 255, 255), 2)
                
                if confidence > 0:
                    conf_text = f"{confidence:.1%}"
                    cv2.putText(frame, conf_text, (left + 6, bottom - 25), font, 0.4, (255, 255, 255), 1)
                elif not is_known:
                    # Add "PERSON" text for unknown faces
                    cv2.putText(frame, "PERSON", (left + 6, bottom - 25), font, 0.4, (255, 255, 255), 1)
            
            # Add system info
            cv2.putText(frame, f"Students: {len(self.known_names)}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Faces: {len(face_locations)}", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
        except Exception as e:
            print(f"❌ Face processing error: {e}")
        
        return frame
    
    def mark_attendance(self, name):
        """Mark attendance with throttling"""
        try:
            current_time = datetime.now().timestamp()
            
            # Throttle to prevent spam (10 seconds)
            if name in self.last_attendance:
                if (current_time - self.last_attendance[name]) < 10:
                    return
            
            # Get roll number for this student
            roll = ""
            if name in self.known_names:
                index = self.known_names.index(name)
                roll = self.known_rolls[index]
            
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            
            # Read or create attendance file
            if os.path.exists(self.attendance_file):
                df = pd.read_csv(self.attendance_file)
            else:
                df = pd.DataFrame(columns=['Name', 'Roll', 'Date', 'Time'])
            
            # Check if already marked today
            today_records = df[(df['Name'] == name) & (df['Date'] == date_str)]
            
            if today_records.empty:
                # New attendance
                new_record = pd.DataFrame({'Name': [name], 'Roll': [roll], 'Date': [date_str], 'Time': [time_str]})
                df = pd.concat([df, new_record], ignore_index=True)
                print(f"✅ New attendance: {name} (Roll: {roll})")
            else:
                # Update time and roll
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Roll'] = str(roll)
                print(f"🔄 Updated: {name} (Roll: {roll})")
            
            df.to_csv(self.attendance_file, index=False)
            self.last_attendance[name] = current_time
            
        except Exception as e:
            print(f"❌ Attendance error: {e}")
    
    def add_student(self, name, roll=""):
        """Add new student"""
        try:
            if not self.current_encodings:
                return False, "No face detected in camera"
            
            if not name or not name.strip():
                return False, "Name is required"
            
            name = name.strip()
            roll = roll.strip() if roll else ""
            
            # Check if name already exists
            if name in self.known_names:
                return False, f"Student '{name}' already enrolled"
            
            # Check if roll number already exists (if provided)
            if roll and roll in self.known_rolls:
                return False, f"Roll number '{roll}' already exists"
            
            # Add to database
            self.known_faces.append(self.current_encodings[0])
            self.known_names.append(name)
            self.known_rolls.append(roll)
            
            if self.save_data():
                print(f"✅ Enrolled: {name} (Roll: {roll})")
                return True, f"Successfully enrolled {name}" + (f" with roll {roll}" if roll else "")
            else:
                return False, "Error saving student data"
                
        except Exception as e:
            print(f"❌ Enrollment error: {e}")
            return False, f"Enrollment error: {e}"
    
    def delete_student(self, name):
        """Delete student enrollment"""
        try:
            if not name or not name.strip():
                return False, "Name is required"
            
            name = name.strip()
            
            # Check if student exists
            if name not in self.known_names:
                return False, f"Student '{name}' not found"
            
            # Find and remove student
            index = self.known_names.index(name)
            self.known_names.pop(index)
            self.known_faces.pop(index)
            self.known_rolls.pop(index)  # Remove corresponding roll number
            
            # Remove from last attendance tracking
            if name in self.last_attendance:
                del self.last_attendance[name]
            
            if self.save_data():
                print(f"🗑️ Deleted: {name}")
                return True, f"Successfully deleted {name}"
            else:
                return False, "Error saving student data"
                
        except Exception as e:
            print(f"❌ Delete error: {e}")
            return False, f"Delete error: {e}"
    
    def get_students(self):
        """Get list of enrolled students with their details"""
        students = []
        for i in range(len(self.known_names)):
            students.append({
                'name': self.known_names[i],
                'roll': self.known_rolls[i]
            })
        return students
    
    def get_attendance_records(self):
        """Get attendance records"""
        try:
            if os.path.exists(self.attendance_file):
                df = pd.read_csv(self.attendance_file)
                # Replace NaN values with empty strings to avoid JSON parsing issues
                df = df.fillna('')
                return df.to_dict('records')
            else:
                return []
        except Exception as e:
            print(f"❌ Error reading attendance: {e}")
            return []

# Initialize the system
attendance_system = WebAttendanceSystem()

@app.route('/')
def index():
    return render_template('attendance.html')

@app.route('/api/camera/start', methods=['POST'])
def start_camera():
    success, message = attendance_system.start_camera()
    return jsonify({'success': success, 'message': message})

@app.route('/api/camera/stop', methods=['POST'])
def stop_camera():
    success, message = attendance_system.stop_camera()
    return jsonify({'success': success, 'message': message})

@app.route('/api/camera/status')
def camera_status():
    return jsonify({'running': attendance_system.running})

@app.route('/api/video/feed')
def video_feed():
    def generate():
        while True:
            if attendance_system.running and attendance_system.cap:
                try:
                    ret, frame = attendance_system.cap.read()
                    if ret:
                        # Flip frame for mirror effect
                        frame = cv2.flip(frame, 1)
                        
                        # Process faces
                        frame = attendance_system.process_faces(frame)
                        
                        # Encode frame as JPEG
                        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
                        frame_bytes = buffer.tobytes()
                        
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                    else:
                        # Send empty frame if can't read
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + b'\r\n')
                except Exception as e:
                    print(f"Video feed error: {e}")
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + b'\r\n')
            else:
                # Camera not running
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + b'\r\n')
            
            time.sleep(0.1)  # 10 FPS
    
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/students', methods=['GET'])
def get_students():
    students = attendance_system.get_students()
    return jsonify({'students': students, 'count': len(students)})

@app.route('/api/students', methods=['POST'])
def add_student():
    data = request.get_json()
    name = data.get('name', '')
    roll = data.get('roll', '')
    
    success, message = attendance_system.add_student(name, roll)
    return jsonify({'success': success, 'message': message})

@app.route('/api/students/<name>', methods=['DELETE'])
def delete_student(name):
    success, message = attendance_system.delete_student(name)
    return jsonify({'success': success, 'message': message})

@app.route('/api/attendance')
def get_attendance():
    records = attendance_system.get_attendance_records()
    return jsonify({'records': records, 'count': len(records)})

@app.route('/api/stats')
def get_stats():
    students = len(attendance_system.known_names)
    records = len(attendance_system.get_attendance_records())
    today = datetime.now().strftime("%Y-%m-%d")
    
    # Count today's attendance
    today_records = [r for r in attendance_system.get_attendance_records() if r.get('Date') == today]
    today_count = len(today_records)
    
    return jsonify({
        'total_students': students,
        'total_records': records,
        'today_attendance': today_count,
        'camera_running': attendance_system.running
    })

if __name__ == '__main__':
    print("🚀 Starting Web Attendance System...")
    print("🌐 Access at: http://127.0.0.1:8080")
    app.run(host='127.0.0.1', port=8080, debug=True, threaded=True)
