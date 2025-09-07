import cv2
import face_recognition
import numpy as np
import pandas as pd
import json
import os
from datetime import datetime
import sys

class RobustAttendance:
    def __init__(self):
        self.known_faces = []
        self.known_names = []
        self.students_file = "students.json"
        self.attendance_file = "attendance.csv"
        
        print("🔧 Initializing system...")
        self.check_camera()
        self.load_data()
        
    def check_camera(self):
        """Test camera access"""
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                print("❌ Camera not accessible")
                print("💡 Try: sudo killall VDCAssistant")
                return False
            
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                print("✅ Camera working")
                return True
            else:
                print("❌ Camera not reading frames")
                return False
        except Exception as e:
            print(f"❌ Camera error: {e}")
            return False
    
    def load_data(self):
        """Load student data with error handling"""
        try:
            if os.path.exists(self.students_file):
                with open(self.students_file, 'r') as f:
                    data = json.load(f)
                    for student in data:
                        self.known_faces.append(np.array(student['encoding']))
                        self.known_names.append(student['name'])
                print(f"✅ Loaded {len(self.known_names)} students")
            else:
                print("📝 No students found - ready to enroll")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            self.known_faces = []
            self.known_names = []
    
    def save_data(self):
        """Save student data with error handling"""
        try:
            data = []
            for i in range(len(self.known_names)):
                data.append({
                    'name': self.known_names[i],
                    'encoding': self.known_faces[i].tolist()
                })
            with open(self.students_file, 'w') as f:
                json.dump(data, f)
            print(f"💾 Saved {len(self.known_names)} students")
            return True
        except Exception as e:
            print(f"❌ Error saving data: {e}")
            return False
    
    def mark_attendance(self, name):
        """Mark attendance with error handling"""
        try:
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            
            # Create or read attendance file
            if os.path.exists(self.attendance_file):
                df = pd.read_csv(self.attendance_file)
            else:
                df = pd.DataFrame(columns=['Name', 'Date', 'Time'])
            
            # Check if already marked today
            today_records = df[(df['Name'] == name) & (df['Date'] == date_str)]
            
            if today_records.empty:
                # New attendance
                new_record = pd.DataFrame({'Name': [name], 'Date': [date_str], 'Time': [time_str]})
                df = pd.concat([df, new_record], ignore_index=True)
                message = f"✅ Marked: {name}"
            else:
                # Update time
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                message = f"🔄 Updated: {name}"
            
            df.to_csv(self.attendance_file, index=False)
            print(message)
            return True
            
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
            return False
    
    def enroll_student(self):
        """Enroll student with robust error handling"""
        print("\n🎯 STUDENT ENROLLMENT")
        print("Position face and press SPACE to capture")
        print("Press ESC to cancel")
        
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                print("❌ Cannot access camera")
                print("💡 Try closing other camera apps")
                return False
            
            # Set camera properties
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            face_encoding = None
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Cannot read camera frame")
                    break
                
                frame_count += 1
                frame = cv2.flip(frame, 1)
                
                # Only process every 5th frame for performance
                if frame_count % 5 == 0:
                    try:
                        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                        face_locations = face_recognition.face_locations(rgb_frame, number_of_times_to_upsample=1)
                        
                        # Draw rectangles around faces
                        for (top, right, bottom, left) in face_locations:
                            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                            cv2.putText(frame, "Press SPACE to capture", (left, top-10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    except Exception as e:
                        print(f"⚠️ Face detection error: {e}")
                        face_locations = []
                
                # Add instructions
                cv2.putText(frame, "SPACE=Capture, ESC=Cancel", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, f"Faces detected: {len(face_locations) if 'face_locations' in locals() else 0}", 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                cv2.imshow('Enroll Student', frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord(' '):  # Space
                    if 'face_locations' in locals() and face_locations:
                        try:
                            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                            if face_encodings:
                                face_encoding = face_encodings[0]
                                print("📸 Face captured successfully!")
                                break
                            else:
                                print("❌ Could not encode face, try again")
                        except Exception as e:
                            print(f"❌ Encoding error: {e}")
                    else:
                        print("❌ No face detected, try again")
                
                elif key == 27:  # ESC
                    print("❌ Enrollment cancelled")
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            
            if face_encoding is not None:
                name = input("👤 Enter student name: ").strip()
                if name:
                    self.known_faces.append(face_encoding)
                    self.known_names.append(name)
                    if self.save_data():
                        print(f"✅ Successfully enrolled: {name}")
                        return True
                else:
                    print("❌ No name entered")
            
            return False
            
        except Exception as e:
            print(f"❌ Enrollment error: {e}")
            try:
                cap.release()
                cv2.destroyAllWindows()
            except:
                pass
            return False
    
    def run_attendance(self):
        """Run attendance with robust error handling"""
        print("\n🎯 ATTENDANCE SYSTEM RUNNING")
        print("Press ESC to quit")
        
        if not self.known_names:
            print("❌ No students enrolled! Please enroll students first.")
            return
        
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                print("❌ Cannot access camera")
                return
            
            # Set camera properties
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            last_attendance = {}
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Cannot read camera frame")
                    break
                
                frame_count += 1
                frame = cv2.flip(frame, 1)
                
                # Process every 10th frame for performance
                if frame_count % 10 == 0:
                    try:
                        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                        rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                        
                        face_locations = face_recognition.face_locations(rgb_frame)
                        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                        
                        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                            # Scale back up
                            top *= 4
                            right *= 4
                            bottom *= 4
                            left *= 4
                            
                            name = "Unknown"
                            color = (0, 0, 255)  # Red
                            
                            if self.known_faces:
                                matches = face_recognition.compare_faces(self.known_faces, face_encoding, tolerance=0.6)
                                if True in matches:
                                    match_index = matches.index(True)
                                    name = self.known_names[match_index]
                                    color = (0, 255, 0)  # Green
                                    
                                    # Mark attendance (throttled to every 10 seconds)
                                    current_time = datetime.now().timestamp()
                                    if name not in last_attendance or (current_time - last_attendance[name]) > 10:
                                        self.mark_attendance(name)
                                        last_attendance[name] = current_time
                            
                            # Draw rectangle and name
                            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                            cv2.rectangle(frame, (left, bottom - 30), (right, bottom), color, cv2.FILLED)
                            cv2.putText(frame, name, (left + 5, bottom - 5), 
                                       cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                    
                    except Exception as e:
                        print(f"⚠️ Processing error: {e}")
                
                # Add info overlay
                cv2.putText(frame, f"Students: {len(self.known_names)}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                cv2.putText(frame, "Press ESC to quit", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                cv2.imshow('Attendance System', frame)
                
                if cv2.waitKey(1) & 0xFF == 27:  # ESC
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            print("✅ Attendance system stopped")
            
        except Exception as e:
            print(f"❌ Attendance error: {e}")
            try:
                cap.release()
                cv2.destroyAllWindows()
            except:
                pass
    
    def view_attendance(self):
        """View attendance with error handling"""
        try:
            if os.path.exists(self.attendance_file):
                df = pd.read_csv(self.attendance_file)
                print("\n📋 ATTENDANCE RECORDS")
                print("=" * 50)
                print(df.to_string(index=False))
            else:
                print("❌ No attendance records found")
        except Exception as e:
            print(f"❌ Error reading attendance: {e}")
    
    def view_students(self):
        """View students with error handling"""
        print("\n👥 ENROLLED STUDENTS")
        print("=" * 30)
        if self.known_names:
            for i, name in enumerate(self.known_names, 1):
                print(f"{i}. {name}")
        else:
            print("No students enrolled yet")
    
    def menu(self):
        """Main menu with error handling"""
        while True:
            try:
                print("\n" + "="*50)
                print("🎓 ROBUST ATTENDANCE SYSTEM")
                print("="*50)
                print("1. 📹 Run Attendance")
                print("2. 👤 Enroll Student")
                print("3. 👥 View Students")
                print("4. 📋 View Attendance")
                print("5. 🔧 Test Camera")
                print("6. 🚪 Exit")
                print("="*50)
                
                choice = input("Choose option (1-6): ").strip()
                
                if choice == '1':
                    self.run_attendance()
                elif choice == '2':
                    self.enroll_student()
                elif choice == '3':
                    self.view_students()
                elif choice == '4':
                    self.view_attendance()
                elif choice == '5':
                    self.check_camera()
                elif choice == '6':
                    print("👋 Goodbye!")
                    break
                else:
                    print("❌ Invalid choice, please try again")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Menu error: {e}")

if __name__ == "__main__":
    try:
        print("🚀 Starting Robust Attendance System...")
        app = RobustAttendance()
        app.menu()
    except Exception as e:
        print(f"❌ System error: {e}")
        print("💡 Try restarting your terminal or checking camera permissions")
