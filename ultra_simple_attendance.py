import cv2
import numpy as np
import json
import os
from datetime import datetime

class UltraSimpleAttendance:
    def __init__(self):
        self.students = {}  # name -> face_data
        self.attendance_file = "simple_attendance.txt"
        self.students_file = "simple_students.json"
        self.load_students()
        
    def load_students(self):
        """Load enrolled students"""
        if os.path.exists(self.students_file):
            try:
                with open(self.students_file, 'r') as f:
                    self.students = json.load(f)
                print(f"✅ Loaded {len(self.students)} students")
            except:
                print("⚠️ Could not load students file")
        else:
            print("📝 No students file found - starting fresh")
    
    def save_students(self):
        """Save students to file"""
        try:
            with open(self.students_file, 'w') as f:
                json.dump(self.students, f)
            print(f"💾 Saved {len(self.students)} students")
        except Exception as e:
            print(f"❌ Error saving students: {e}")
    
    def mark_attendance(self, name):
        """Mark attendance in simple text file"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(self.attendance_file, 'a') as f:
                f.write(f"{name},{timestamp}\n")
            print(f"✅ Attendance: {name} at {timestamp}")
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
    
    def basic_face_compare(self, face1, face2):
        """Very basic face comparison using simple pixel matching"""
        try:
            if face1.shape != face2.shape:
                face1 = cv2.resize(face1, (face2.shape[1], face2.shape[0]))
            
            # Convert to grayscale and normalize
            gray1 = cv2.cvtColor(face1, cv2.COLOR_BGR2GRAY) if len(face1.shape) == 3 else face1
            gray2 = cv2.cvtColor(face2, cv2.COLOR_BGR2GRAY) if len(face2.shape) == 3 else face2
            
            # Simple similarity calculation
            diff = cv2.absdiff(gray1, gray2)
            similarity = 1.0 - (np.sum(diff) / (gray1.shape[0] * gray1.shape[1] * 255))
            
            return similarity > 0.7  # 70% similarity threshold
        except:
            return False
    
    def enroll_student(self):
        """Enroll a new student with basic face detection"""
        print("\n🎯 STUDENT ENROLLMENT")
        print("Look at camera and press 's' to save face")
        print("Press 'q' to cancel")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot access camera")
            return
        
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        saved_face = None
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Cannot read from camera")
                break
            
            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Detect faces using basic Haar cascades
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            # Draw rectangles around faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, "Press 's' to save", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Instructions
            cv2.putText(frame, "Press 's' to save face, 'q' to quit", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Enroll Student - Simple Version', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('s') and len(faces) > 0:
                # Save the largest face
                largest_face = max(faces, key=lambda face: face[2] * face[3])
                x, y, w, h = largest_face
                saved_face = gray[y:y+h, x:x+w]
                print("📸 Face captured!")
                break
            elif key == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if saved_face is not None:
            name = input("👤 Enter student name: ").strip()
            if name:
                # Convert face to list for JSON storage
                face_data = cv2.resize(saved_face, (100, 100)).tolist()
                self.students[name] = face_data
                self.save_students()
                print(f"✅ Successfully enrolled: {name}")
            else:
                print("❌ No name provided")
        else:
            print("❌ No face captured")
    
    def run_attendance(self):
        """Run attendance with basic face recognition"""
        print("\n🎯 ATTENDANCE RUNNING")
        print("Press 'q' to quit")
        
        if not self.students:
            print("❌ No students enrolled yet!")
            return
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot access camera")
            return
        
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        last_attendance = {}
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            for (x, y, w, h) in faces:
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (100, 100))
                
                # Check against all enrolled students
                name = "Unknown"
                color = (0, 0, 255)  # Red
                
                for student_name, stored_face_data in self.students.items():
                    stored_face = np.array(stored_face_data, dtype=np.uint8)
                    
                    if self.basic_face_compare(face_roi, stored_face):
                        name = student_name
                        color = (0, 255, 0)  # Green
                        
                        # Mark attendance (throttled)
                        current_time = datetime.now().timestamp()
                        if name not in last_attendance or (current_time - last_attendance[name]) > 10:
                            self.mark_attendance(name)
                            last_attendance[name] = current_time
                        break
                
                # Draw rectangle and name
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, name, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Show info
            cv2.putText(frame, f"Students: {len(self.students)}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to quit", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Simple Attendance System', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
    
    def view_attendance(self):
        """View attendance records"""
        print("\n📋 ATTENDANCE RECORDS")
        print("=" * 40)
        try:
            if os.path.exists(self.attendance_file):
                with open(self.attendance_file, 'r') as f:
                    lines = f.readlines()
                    if lines:
                        for line in lines[-10:]:  # Show last 10 records
                            print(line.strip())
                    else:
                        print("No attendance records found")
            else:
                print("No attendance file found")
        except Exception as e:
            print(f"Error reading attendance: {e}")
    
    def view_students(self):
        """View enrolled students"""
        print("\n👥 ENROLLED STUDENTS")
        print("=" * 30)
        if self.students:
            for i, name in enumerate(self.students.keys(), 1):
                print(f"{i}. {name}")
        else:
            print("No students enrolled")
    
    def menu(self):
        """Simple menu"""
        while True:
            print("\n" + "="*40)
            print("🎓 SIMPLE ATTENDANCE SYSTEM")
            print("="*40)
            print("1. 📹 Run Attendance")
            print("2. 👤 Enroll Student") 
            print("3. 👥 View Students")
            print("4. 📋 View Attendance")
            print("5. 🚪 Exit")
            
            choice = input("Choose (1-5): ").strip()
            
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
                print("❌ Invalid choice")

if __name__ == "__main__":
    print("🚀 Starting Ultra Simple Attendance System...")
    print("📝 Uses basic OpenCV face detection (no complex libraries)")
    app = UltraSimpleAttendance()
    app.menu()
