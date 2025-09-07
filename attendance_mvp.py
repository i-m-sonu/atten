import cv2
import face_recognition
import json
import os
from datetime import datetime

class AttendanceMVP:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.students_file = "students.json"
        self.attendance_file = "attendance.txt"
        self.load_students()
        
    def load_students(self):
        """Load enrolled students"""
        if os.path.exists(self.students_file):
            with open(self.students_file, 'r') as f:
                data = json.load(f)
                self.known_face_encodings = [np.array(enc) for enc in data['encodings']]
                self.known_face_names = data['names']
                print(f"Loaded {len(self.known_face_names)} students")
        else:
            print("No students enrolled yet")
    
    def save_students(self):
        """Save enrolled students"""
        data = {
            'encodings': [enc.tolist() for enc in self.known_face_encodings],
            'names': self.known_face_names
        }
        with open(self.students_file, 'w') as f:
            json.dump(data, f)
    
    def enroll_student(self, name):
        """Enroll a new student using camera"""
        print(f"Enrolling student: {name}")
        print("Look at the camera and press SPACE when ready, or ESC to cancel")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Camera not accessible")
            return False
            
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Show preview
            cv2.putText(frame, f"Enrolling: {name}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, "Press SPACE to capture, ESC to cancel", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow('Enrollment', frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                print("Enrollment cancelled")
                cap.release()
                cv2.destroyAllWindows()
                return False
            elif key == 32:  # SPACE
                # Capture and encode face
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                face_locations = face_recognition.face_locations(rgb_frame)
                
                if len(face_locations) == 1:
                    face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
                    self.known_face_encodings.append(face_encoding)
                    self.known_face_names.append(name)
                    self.save_students()
                    print(f"✅ {name} enrolled successfully!")
                    cap.release()
                    cv2.destroyAllWindows()
                    return True
                else:
                    print(f"Error: Found {len(face_locations)} faces. Please ensure only one face is visible.")
        
        cap.release()
        cv2.destroyAllWindows()
        return False
    
    def mark_attendance(self, name):
        """Mark attendance for a student"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.attendance_file, 'a') as f:
            f.write(f"{timestamp},{name}\n")
        print(f"✅ Attendance marked for {name} at {timestamp}")
    
    def run_attendance(self):
        """Run the attendance system"""
        print("Starting Attendance System...")
        print("Press 'q' to quit, 'e' to enroll new student")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Camera not accessible")
            return
        
        # Keep track of recently marked attendance (avoid duplicates)
        recent_attendance = {}
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Find faces in frame
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            # Process each face
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Check if face matches any known student
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding, tolerance=0.6)
                name = "Unknown"
                color = (0, 0, 255)  # Red for unknown
                
                if True in matches:
                    match_index = matches.index(True)
                    name = self.known_face_names[match_index]
                    color = (0, 255, 0)  # Green for known
                    
                    # Mark attendance (avoid duplicates within 30 seconds)
                    current_time = datetime.now()
                    if name not in recent_attendance or \
                       (current_time - recent_attendance[name]).seconds > 30:
                        self.mark_attendance(name)
                        recent_attendance[name] = current_time
                
                # Draw rectangle and name
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.putText(frame, name, (left, top - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)
            
            # Show status
            cv2.putText(frame, f"Students: {len(self.known_face_names)}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to quit, 'e' to enroll", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow('Attendance System', frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('e'):
                # Enroll new student
                cap.release()
                cv2.destroyAllWindows()
                
                name = input("Enter student name: ").strip()
                if name:
                    self.enroll_student(name)
                
                # Restart camera
                cap = cv2.VideoCapture(0)
        
        cap.release()
        cv2.destroyAllWindows()
        print("Attendance system stopped")

if __name__ == "__main__":
    import numpy as np
    
    # Create system
    system = AttendanceMVP()
    
    # Simple menu
    while True:
        print("\n=== Attendance System MVP ===")
        print("1. Run Attendance")
        print("2. Enroll Student")
        print("3. View Students")
        print("4. Exit")
        
        choice = input("Choose option: ").strip()
        
        if choice == '1':
            system.run_attendance()
        elif choice == '2':
            name = input("Enter student name: ").strip()
            if name:
                system.enroll_student(name)
        elif choice == '3':
            print(f"Enrolled students: {system.known_face_names}")
        elif choice == '4':
            break
        else:
            print("Invalid choice")
    
    print("Goodbye!")
