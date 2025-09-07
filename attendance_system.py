import cv2
import tkinter as tk
from tkinter import messagebox, simpledialog
import face_recognition
import numpy as np
import pandas as pd
import os
from datetime import datetime
from PIL import Image, ImageTk
import json

os.environ['TK_SILENCE_DEPRECATION'] = '1'

class AttendanceSystem:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Attendance System MVP")
        self.root.geometry("800x600")
        
        self.cap = None
        self.known_faces = []
        self.known_names = []
        self.running = False
        
        self.load_data()
        self.create_gui()
        
        print("MVP Attendance System Ready!")
    
    def create_gui(self):
        # Title
        tk.Label(self.root, text="Attendance System", font=("Arial", 20, "bold")).pack(pady=10)
        
        # Camera display
        self.video_label = tk.Label(self.root, text="Camera will appear here", 
                                   bg="black", fg="white", width=80, height=25)
        self.video_label.pack(pady=10)
        
        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Start Camera", command=self.start_camera,
                 font=("Arial", 12), bg="green", fg="white").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Stop Camera", command=self.stop_camera,
                 font=("Arial", 12), bg="red", fg="white").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Add Student", command=self.add_student,
                 font=("Arial", 12), bg="blue", fg="white").pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="View Attendance", command=self.view_attendance,
                 font=("Arial", 12), bg="orange", fg="white").pack(side=tk.LEFT, padx=5)
        
        # Status
        self.status = tk.Label(self.root, text="Ready", font=("Arial", 12))
        self.status.pack(pady=5)
    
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
        """Start camera"""
        try:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error", "Cannot access camera")
                return
            
            self.running = True
            self.status.config(text="Camera running")
            self.update_frame()
            print("Camera started")
        except Exception as e:
            messagebox.showerror("Error", f"Camera error: {e}")
    
    def stop_camera(self):
        """Stop camera"""
        self.running = False
        if self.cap:
            self.cap.release()
        self.video_label.config(image="", text="Camera stopped")
        self.status.config(text="Camera stopped")
        print("Camera stopped")
    
    def update_frame(self):
        """Update video frame"""
        if not self.running or not self.cap:
            return
        
        ret, frame = self.cap.read()
        if not ret:
            return
        
        # Flip frame
        frame = cv2.flip(frame, 1)
        
        # Face recognition
        frame = self.process_faces(frame)
        
        # Convert to PhotoImage
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame_pil = Image.fromarray(frame_rgb)
        frame_pil = frame_pil.resize((640, 480), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(frame_pil)
        
        self.video_label.config(image=photo, text="")
        self.video_label.image = photo
        
        # Schedule next update
        self.root.after(30, self.update_frame)
    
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
                self.status.config(text=f"Attendance marked: {name}")
            else:
                # Update time
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv("attendance.csv", index=False)
                self.status.config(text=f"Updated: {name}")
        except:
            pass
    
    def add_student(self):
        """Add new student"""
        if not self.running:
            messagebox.showinfo("Info", "Start camera first")
            return
        
        if not hasattr(self, 'current_encodings') or not self.current_encodings:
            messagebox.showinfo("Info", "No face detected")
            return
        
        name = simpledialog.askstring("Add Student", "Enter student name:")
        if not name:
            return
        
        # Add to database
        self.known_faces.append(self.current_encodings[0])
        self.known_names.append(name)
        self.save_data()
        
        messagebox.showinfo("Success", f"Added student: {name}")
    
    def view_attendance(self):
        """View attendance records"""
        try:
            df = pd.read_csv("attendance.csv")
            
            window = tk.Toplevel(self.root)
            window.title("Attendance Records")
            window.geometry("500x400")
            
            tk.Label(window, text="Attendance Records", font=("Arial", 16, "bold")).pack(pady=10)
            
            # Text widget with scrollbar
            text_frame = tk.Frame(window)
            text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            text_widget = tk.Text(text_frame, font=("Courier", 10))
            scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
            text_widget.config(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Add data
            text_widget.insert(tk.END, "Name\t\tDate\t\tTime\n")
            text_widget.insert(tk.END, "-" * 40 + "\n")
            
            for _, row in df.iterrows():
                text_widget.insert(tk.END, f"{row['Name']}\t\t{row['Date']}\t{row['Time']}\n")
            
            text_widget.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Cannot read attendance: {e}")
    
    def run(self):
        """Run the application"""
        def on_close():
            self.stop_camera()
            self.root.destroy()
        
        self.root.protocol("WM_DELETE_WINDOW", on_close)
        self.root.mainloop()

if __name__ == "__main__":
    app = AttendanceSystem()
    app.run()
