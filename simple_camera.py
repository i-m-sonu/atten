#!/usr/bin/env python3
"""
Super Simple Camera GUI - Guaranteed to work
"""

import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import cv2
import tkinter as tk
from PIL import Image, ImageTk
import face_recognition
import numpy as np
import json
from datetime import datetime
import pandas as pd

class SimpleCameraGUI:
    def __init__(self):
        # Create main window
        self.root = tk.Tk()
        self.root.title("📹 Simple Attendance Camera")
        self.root.geometry("900x700")
        
        # Variables
        self.cap = None
        self.is_running = False
        self.known_faces = []
        self.known_names = []
        self.known_rolls = []
        
        # Load data
        self.load_data()
        
        # Create GUI
        self.create_gui()
        
        print("🎉 Simple Camera GUI Ready!")
        print(f"Students loaded: {len(self.known_names)}")
    
    def create_gui(self):
        # Title
        title = tk.Label(self.root, text="📹 CAMERA ATTENDANCE SYSTEM", 
                        font=("Arial", 20, "bold"), fg="blue")
        title.pack(pady=10)
        
        # Camera frame
        self.camera_frame = tk.Frame(self.root, bg="black", width=640, height=480)
        self.camera_frame.pack(pady=10)
        self.camera_frame.pack_propagate(False)
        
        # Video label
        self.video_label = tk.Label(self.camera_frame, text="CAMERA WILL APPEAR HERE\nClick START to begin", 
                                   font=("Arial", 16, "bold"), fg="white", bg="black")
        self.video_label.pack(expand=True)
        
        # Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        self.start_btn = tk.Button(button_frame, text="🟢 START CAMERA", 
                                  command=self.start_camera, 
                                  font=("Arial", 14, "bold"), 
                                  bg="green", fg="white", width=15)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = tk.Button(button_frame, text="🔴 STOP CAMERA", 
                                 command=self.stop_camera, 
                                 font=("Arial", 14, "bold"), 
                                 bg="red", fg="white", width=15)
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        self.add_btn = tk.Button(button_frame, text="➕ ADD STUDENT", 
                                command=self.add_student, 
                                font=("Arial", 14, "bold"), 
                                bg="blue", fg="white", width=15)
        self.add_btn.pack(side=tk.LEFT, padx=10)
        
        # Status
        self.status = tk.Label(self.root, text="Ready to start camera", 
                              font=("Arial", 12), fg="blue")
        self.status.pack(pady=10)
    
    def load_data(self):
        """Load student data"""
        try:
            if os.path.exists("students_data.json"):
                with open("students_data.json", 'r') as f:
                    data = json.load(f)
                    for student in data:
                        self.known_faces.append(np.array(student['encoding']))
                        self.known_names.append(student['name'])
                        self.known_rolls.append(student['roll'])
        except Exception as e:
            print(f"Error loading data: {e}")
    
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
            with open("students_data.json", 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def mark_attendance(self, name, roll):
        """Mark attendance"""
        try:
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            
            # Read existing attendance
            try:
                df = pd.read_csv("attendance.csv")
            except:
                df = pd.DataFrame(columns=['Name', 'Roll', 'Date', 'Time'])
            
            # Check if already marked today
            today_records = df[(df['Name'] == name) & (df['Date'] == date_str)]
            
            if today_records.empty:
                # New attendance
                new_record = pd.DataFrame({
                    'Name': [name], 'Roll': [roll], 
                    'Date': [date_str], 'Time': [time_str]
                })
                df = pd.concat([df, new_record], ignore_index=True)
                df.to_csv("attendance.csv", index=False)
                self.status.config(text=f"✅ ATTENDANCE MARKED: {name} at {time_str}")
            else:
                # Update time
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv("attendance.csv", index=False)
                self.status.config(text=f"🔄 UPDATED: {name} at {time_str}")
                
        except Exception as e:
            print(f"Error marking attendance: {e}")
    
    def start_camera(self):
        """Start camera"""
        try:
            print("Starting camera...")
            self.cap = cv2.VideoCapture(0)
            
            if not self.cap.isOpened():
                self.status.config(text="❌ Cannot open camera!")
                return
            
            # Test read
            ret, frame = self.cap.read()
            if not ret:
                self.status.config(text="❌ Cannot read from camera!")
                self.cap.release()
                return
            
            self.is_running = True
            self.status.config(text="🟢 Camera started - Face detection active")
            print("✅ Camera started!")
            
            # Start video loop
            self.video_loop()
            
        except Exception as e:
            self.status.config(text=f"❌ Camera error: {e}")
            print(f"Camera error: {e}")
    
    def stop_camera(self):
        """Stop camera"""
        self.is_running = False
        if self.cap:
            self.cap.release()
        
        self.video_label.config(image="", text="CAMERA STOPPED\nClick START to resume")
        self.status.config(text="🔴 Camera stopped")
        print("Camera stopped")
    
    def video_loop(self):
        """Main video processing loop"""
        if not self.is_running or not self.cap:
            return
        
        try:
            ret, frame = self.cap.read()
            if not ret:
                return
            
            # Flip frame
            frame = cv2.flip(frame, 1)
            
            # Face recognition
            frame = self.process_frame(frame)
            
            # Convert to PhotoImage
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_pil = Image.fromarray(frame_rgb)
            frame_pil = frame_pil.resize((640, 480), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(frame_pil)
            
            # Update display
            self.video_label.config(image=photo, text="")
            self.video_label.image = photo
            
            # Schedule next update
            self.root.after(30, self.video_loop)
            
        except Exception as e:
            print(f"Error in video loop: {e}")
            if self.is_running:
                self.root.after(100, self.video_loop)
    
    def process_frame(self, frame):
        """Process frame for face recognition"""
        try:
            if not self.known_faces:
                return frame
            
            # Detect faces
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            face_locations = face_recognition.face_locations(rgb_frame)
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            # Store current encodings for adding new students
            self.current_encodings = face_encodings
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Scale back up
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                # Check matches
                matches = face_recognition.compare_faces(self.known_faces, face_encoding)
                name = "Unknown"
                roll = ""
                color = (0, 0, 255)  # Red
                
                if True in matches:
                    match_index = matches.index(True)
                    name = self.known_names[match_index]
                    roll = self.known_rolls[match_index]
                    color = (0, 255, 0)  # Green
                    
                    # Mark attendance (with throttling)
                    if not hasattr(self, 'last_mark_time'):
                        self.last_mark_time = {}
                    
                    import time
                    current_time = time.time()
                    if name not in self.last_mark_time or current_time - self.last_mark_time[name] > 3:
                        self.mark_attendance(name, roll)
                        self.last_mark_time[name] = current_time
                
                # Draw rectangle and text
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                
                text = f"{name} ({roll})" if roll else name
                cv2.putText(frame, text, (left + 6, bottom - 6), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                
                if name == "Unknown":
                    cv2.putText(frame, "Click ADD STUDENT", (left, top - 10), 
                               cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 0, 255), 1)
            
        except Exception as e:
            print(f"Error processing frame: {e}")
        
        return frame
    
    def add_student(self):
        """Add new student"""
        if not self.is_running:
            tk.messagebox.showinfo("Info", "Start camera first!")
            return
        
        if not hasattr(self, 'current_encodings') or not self.current_encodings:
            tk.messagebox.showinfo("Info", "No face detected!")
            return
        
        # Simple dialog
        name = tk.simpledialog.askstring("Add Student", "Enter student name:")
        if not name:
            return
        
        roll = tk.simpledialog.askstring("Add Student", "Enter roll number:")
        if not roll:
            return
        
        # Add to database
        self.known_faces.append(self.current_encodings[0])
        self.known_names.append(name)
        self.known_rolls.append(roll)
        self.save_data()
        
        self.status.config(text=f"✅ Added student: {name} ({roll})")
        tk.messagebox.showinfo("Success", f"Student {name} ({roll}) added!")
    
    def run(self):
        """Run the application"""
        def on_close():
            self.stop_camera()
            self.root.destroy()
        
        self.root.protocol("WM_DELETE_WINDOW", on_close)
        self.root.mainloop()

if __name__ == "__main__":
    import tkinter.messagebox
    import tkinter.simpledialog
    
    print("🚀 Starting Simple Camera GUI...")
    app = SimpleCameraGUI()
    app.run()
