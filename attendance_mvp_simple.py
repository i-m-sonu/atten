import cv2
import face_recognition
import numpy as np
import pandas as pd
import os
import json
from datetime import datetime

class SimpleAttendance:
    def __init__(self):
        self.known_faces = []
        self.known_names = []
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
                print(f"✅ Loaded {len(self.known_names)} students")
            except:
                print("❌ Error loading students")
        else:
            print("📝 No students found - ready to enroll")
    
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
        print(f"💾 Saved {len(self.known_names)} students")
    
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
                print(f"✅ Attendance marked: {name} at {time_str}")
            else:
                # Update time
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv("attendance.csv", index=False)
                print(f"🔄 Updated time: {name} at {time_str}")
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
    
    def enroll_student(self):
        """Enroll a new student"""
        print("\n🎯 STUDENT ENROLLMENT")
        print("Position your face in the camera and press SPACE when ready")
        print("Press 'q' to cancel")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot access camera")
            return
        
        face_encoding = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip frame
            frame = cv2.flip(frame, 1)
            
            # Find faces
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            
            # Draw rectangles around faces
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.putText(frame, "Press SPACE to capture", (left, top-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Show instructions
            cv2.putText(frame, "Position face and press SPACE", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to cancel", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Enroll Student - MVP Attendance', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord(' '):  # Space to capture
                if face_locations:
                    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                    if face_encodings:
                        face_encoding = face_encodings[0]
                        break
                    else:
                        print("❌ Could not encode face, try again")
                else:
                    print("❌ No face detected, try again")
            elif key == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if face_encoding is not None:
            name = input("👤 Enter student name: ").strip()
            if name:
                self.known_faces.append(face_encoding)
                self.known_names.append(name)
                self.save_data()
                print(f"✅ Successfully enrolled: {name}")
            else:
                print("❌ No name entered, enrollment cancelled")
        else:
            print("❌ Enrollment cancelled")
    
    def run_attendance(self):
        """Run attendance recognition"""
        print("\n🎯 ATTENDANCE SYSTEM RUNNING")
        print("Press 'q' to quit")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot access camera")
            return
        
        last_recognition = {}
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Flip frame
            frame = cv2.flip(frame, 1)
            
            # Find faces every few frames for performance
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                name = "Unknown"
                color = (0, 0, 255)  # Red
                
                if self.known_faces:
                    matches = face_recognition.compare_faces(self.known_faces, face_encoding, tolerance=0.6)
                    if True in matches:
                        match_index = matches.index(True)
                        name = self.known_names[match_index]
                        color = (0, 255, 0)  # Green
                        
                        # Mark attendance (with throttling)
                        current_time = datetime.now().timestamp()
                        if name not in last_recognition or (current_time - last_recognition[name]) > 5:
                            self.mark_attendance(name)
                            last_recognition[name] = current_time
                
                # Draw rectangle and name
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 30), (right, bottom), color, cv2.FILLED)
                cv2.putText(frame, name, (left + 5, bottom - 5), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
            
            # Show info
            cv2.putText(frame, f"Students: {len(self.known_names)}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to quit", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Attendance System - MVP', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def view_attendance(self):
        """View attendance records"""
        try:
            df = pd.read_csv("attendance.csv")
            print("\n📋 ATTENDANCE RECORDS")
            print("=" * 50)
            print(df.to_string(index=False))
        except:
            print("❌ No attendance records found")
    
    def view_students(self):
        """View enrolled students"""
        print("\n👥 ENROLLED STUDENTS")
        print("=" * 30)
        if self.known_names:
            for i, name in enumerate(self.known_names, 1):
                print(f"{i}. {name}")
        else:
            print("No students enrolled yet")
    
    def menu(self):
        """Main menu"""
        while True:
            print("\n" + "="*50)
            print("🎓 ATTENDANCE SYSTEM MVP")
            print("="*50)
            print("1. 📹 Run Attendance (Camera)")
            print("2. 👤 Enroll New Student")
            print("3. 👥 View Students")
            print("4. 📋 View Attendance")
            print("5. 🚪 Exit")
            print("="*50)
            
            choice = input("Choose option (1-5): ").strip()
            
            if choice == '1':
                self.run_attendance()
            elif choice == '2':
                self.enroll_student()
            elif choice == '3':
                self.view_students()
            elif choice == '4':
                self.view_attendance()
            elif choice == '5':
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice, try again")

if __name__ == "__main__":
    print("🚀 Starting Attendance System MVP...")
    app = SimpleAttendance()
    app.menu()
