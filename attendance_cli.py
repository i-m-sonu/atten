#!/usr/bin/env python3
"""
Command-line based attendance system for testing
"""

import cv2
import face_recognition
import numpy as np
import pandas as pd
import json
import os
from datetime import datetime

class CommandLineAttendance:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_rolls = []
        
        # Data files
        self.students_file = "students_data.json"
        self.attendance_file = "attendance.csv"
        
        # Load existing data
        self.load_student_data()
        self.setup_attendance_file()
        
        print("🎓 COMMAND-LINE ATTENDANCE SYSTEM")
        print("=" * 50)
        print(f"📚 Loaded {len(self.known_face_names)} students")
        print("Press 'q' to quit, 'a' to add student, 's' to show attendance")
        print("=" * 50)
    
    def load_student_data(self):
        """Load student data from JSON file"""
        if os.path.exists(self.students_file):
            try:
                with open(self.students_file, 'r') as f:
                    data = json.load(f)
                    for student in data:
                        encoding = np.array(student['encoding'])
                        self.known_face_encodings.append(encoding)
                        self.known_face_names.append(student['name'])
                        self.known_face_rolls.append(student['roll'])
            except Exception as e:
                print(f"❌ Error loading student data: {e}")
    
    def save_student_data(self):
        """Save student data to JSON file"""
        data = []
        for i in range(len(self.known_face_names)):
            data.append({
                'name': self.known_face_names[i],
                'roll': self.known_face_rolls[i],
                'encoding': self.known_face_encodings[i].tolist()
            })
        
        with open(self.students_file, 'w') as f:
            json.dump(data, f)
    
    def setup_attendance_file(self):
        """Create attendance CSV file if it doesn't exist"""
        if not os.path.exists(self.attendance_file):
            df = pd.DataFrame(columns=['Name', 'Roll', 'Date', 'Time'])
            df.to_csv(self.attendance_file, index=False)
    
    def mark_attendance(self, name, roll):
        """Mark attendance for a student"""
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        try:
            df = pd.read_csv(self.attendance_file)
            today_attendance = df[(df['Name'] == name) & (df['Date'] == date_str)]
            
            if today_attendance.empty:
                new_record = pd.DataFrame({
                    'Name': [name],
                    'Roll': [roll],
                    'Date': [date_str],
                    'Time': [time_str]
                })
                df = pd.concat([df, new_record], ignore_index=True)
                df.to_csv(self.attendance_file, index=False)
                print(f"✅ NEW: Attendance marked for {name} at {time_str}")
                return True
            else:
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv(self.attendance_file, index=False)
                print(f"🔄 UPDATE: {name} seen again at {time_str}")
                return True
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
            return False
    
    def add_student_from_frame(self, face_encoding):
        """Add a new student"""
        print("\n➕ Adding new student...")
        name = input("Enter student name: ").strip()
        roll = input("Enter roll number: ").strip()
        
        if name and roll:
            self.known_face_encodings.append(face_encoding)
            self.known_face_names.append(name)
            self.known_face_rolls.append(roll)
            self.save_student_data()
            print(f"✅ Added {name} ({roll}) to database")
            return True
        else:
            print("❌ Invalid input. Student not added.")
            return False
    
    def show_attendance(self):
        """Show today's attendance"""
        try:
            df = pd.read_csv(self.attendance_file)
            today = datetime.now().strftime("%Y-%m-%d")
            today_records = df[df['Date'] == today]
            
            print(f"\n📊 Today's Attendance ({today}):")
            print("-" * 40)
            if today_records.empty:
                print("No attendance records for today")
            else:
                for _, row in today_records.iterrows():
                    print(f"👤 {row['Name']} ({row['Roll']}) - {row['Time']}")
            print("-" * 40)
        except Exception as e:
            print(f"❌ Error reading attendance: {e}")
    
    def run(self):
        """Run the attendance system"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot access camera")
            return
        
        print("📹 Camera started! Show your face to the camera...")
        
        pending_face_encoding = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                continue
            
            # Resize for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Find faces
            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            # Process each face
            for face_encoding, face_location in zip(face_encodings, face_locations):
                # Scale back up face locations
                top, right, bottom, left = face_location
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                # Check if face matches known faces
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
                name = "Unknown"
                roll = ""
                color = (0, 0, 255)  # Red for unknown
                
                if True in matches:
                    face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                    best_match_index = np.argmin(face_distances)
                    
                    if matches[best_match_index]:
                        name = self.known_face_names[best_match_index]
                        roll = self.known_face_rolls[best_match_index]
                        color = (0, 255, 0)  # Green for known
                        
                        self.mark_attendance(name, roll)
                else:
                    pending_face_encoding = face_encoding
                
                # Draw rectangle and label
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                
                display_text = f"{name} ({roll})" if roll else name
                cv2.putText(frame, display_text, (left + 6, bottom - 6), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                
                if name == "Unknown":
                    cv2.putText(frame, "Press 'a' to add student", (left, top - 10), 
                               cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 0, 255), 1)
            
            # Show the frame
            cv2.imshow('Attendance System - Press q to quit, a to add student, s for attendance', frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('a') and pending_face_encoding is not None:
                self.add_student_from_frame(pending_face_encoding)
                pending_face_encoding = None
            elif key == ord('s'):
                self.show_attendance()
        
        cap.release()
        cv2.destroyAllWindows()
        print("👋 Attendance system closed")

if __name__ == "__main__":
    app = CommandLineAttendance()
    app.run()
