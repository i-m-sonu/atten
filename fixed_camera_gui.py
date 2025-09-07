#!/usr/bin/env python3
"""
Fixed Camera Display for GUI Attendance System
"""

import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import cv2
import tkinter as tk
from tkinter import ttk, messagebox
import face_recognition
import numpy as np
import pandas as pd
from datetime import datetime
from PIL import Image, ImageTk
import json
import threading
import time

class FixedCameraGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎓 Attendance System - Camera Fixed")
        self.root.geometry("1200x800")
        
        # Force window to front
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after(100, lambda: self.root.attributes('-topmost', False))
        
        # Initialize variables
        self.cap = None
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_rolls = []
        self.camera_running = False
        self.current_face_encodings = []
        self.video_thread = None
        
        # Data files
        self.students_file = "students_data.json"
        self.attendance_file = "attendance.csv"
        
        # Load existing data
        self.load_student_data()
        self.setup_attendance_file()
        
        # Create GUI
        self.setup_gui()
        
        print("🎉 Fixed Camera GUI Started!")
        print(f"📚 Students loaded: {len(self.known_face_names)}")
        
        # Auto-start camera for testing
        self.root.after(1000, self.start_camera)
    
    def setup_gui(self):
        # Main container with better layout
        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="🎓 Attendance System - Live Camera", 
                              font=("Arial", 18, "bold"), fg="darkblue", bg="white")
        title_label.pack(pady=(0, 15))
        
        # Main content area
        content_frame = tk.Frame(main_frame, bg="white")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side - Camera (larger)
        camera_frame = tk.LabelFrame(content_frame, text="📹 Live Camera Feed", 
                                    font=("Arial", 12, "bold"), bg="white", padx=10, pady=10)
        camera_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        # Camera display with fixed size
        self.camera_display = tk.Label(camera_frame, 
                                      text="📷 CAMERA LOADING...\n\nPlease wait...", 
                                      font=("Arial", 16, "bold"),
                                      bg="black", fg="white",
                                      width=80, height=30)
        self.camera_display.pack(expand=True, padx=10, pady=10)
        
        # Right side - Controls (compact)
        control_frame = tk.LabelFrame(content_frame, text="🎮 Controls", 
                                     font=("Arial", 12, "bold"), bg="white", padx=15, pady=15)
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Camera status
        self.camera_status = tk.Label(control_frame, text="📹 Camera: OFF", 
                                     font=("Arial", 12, "bold"), bg="white", fg="red")
        self.camera_status.pack(pady=10)
        
        # Start/Stop buttons
        self.start_btn = tk.Button(control_frame, text="🟢 START CAMERA", 
                                  command=self.start_camera,
                                  font=("Arial", 12, "bold"),
                                  bg="green", fg="white", width=15, height=2)
        self.start_btn.pack(pady=5)
        
        self.stop_btn = tk.Button(control_frame, text="🔴 STOP CAMERA", 
                                 command=self.stop_camera,
                                 font=("Arial", 12, "bold"),
                                 bg="red", fg="white", width=15, height=2)
        self.stop_btn.pack(pady=5)
        
        # Separator
        tk.Label(control_frame, text="─" * 20, bg="white").pack(pady=15)
        
        # Student controls
        tk.Label(control_frame, text="👥 Student Management", 
                font=("Arial", 11, "bold"), bg="white").pack(pady=(0, 10))
        
        tk.Button(control_frame, text="➕ Add Student", 
                 command=self.add_student_dialog,
                 font=("Arial", 10), bg="lightblue", width=15).pack(pady=2)
        
        tk.Button(control_frame, text="📋 View Students", 
                 command=self.show_students,
                 font=("Arial", 10), bg="lightyellow", width=15).pack(pady=2)
        
        tk.Button(control_frame, text="📊 View Attendance", 
                 command=self.show_attendance,
                 font=("Arial", 10), bg="lightgreen", width=15).pack(pady=2)
        
        # Bottom status bar
        status_frame = tk.Frame(main_frame, bg="lightgray", height=50)
        status_frame.pack(fill=tk.X, pady=(15, 0))
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="🟡 System Ready - Camera will start automatically", 
                                    font=("Arial", 11), bg="lightgray", anchor="w")
        self.status_label.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.time_label = tk.Label(status_frame, text="", 
                                  font=("Arial", 11), bg="lightgray", anchor="e")
        self.time_label.pack(side=tk.RIGHT, padx=10, pady=10)
        
        # Start time updates
        self.update_time()
    
    def update_time(self):
        current_time = datetime.now().strftime("🕐 %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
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
                self.status_label.config(text=f"✅ NEW ATTENDANCE: {name} at {time_str}")
                return True
            else:
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv(self.attendance_file, index=False)
                self.status_label.config(text=f"🔄 UPDATED: {name} at {time_str}")
                return True
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
            return False
    
    def start_camera(self):
        """Start camera with better error handling"""
        if self.camera_running:
            return
        
        try:
            print("🔄 Attempting to start camera...")
            self.status_label.config(text="🔄 Starting camera...")
            self.camera_status.config(text="📹 Camera: STARTING...", fg="orange")
            
            # Release any existing camera
            if self.cap:
                self.cap.release()
            
            # Try to open camera
            self.cap = cv2.VideoCapture(0)
            
            # Set camera properties for better performance
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            # Wait a moment for camera to initialize
            time.sleep(2)
            
            if not self.cap.isOpened():
                raise Exception("Cannot open camera")
            
            # Test frame capture
            ret, frame = self.cap.read()
            if not ret:
                raise Exception("Cannot read from camera")
            
            # Success!
            self.camera_running = True
            self.camera_status.config(text="📹 Camera: ON", fg="green")
            self.status_label.config(text="🟢 Camera started successfully - Face detection active")
            
            print("✅ Camera started successfully!")
            
            # Start the video update loop
            self.update_video_feed()
            
        except Exception as e:
            error_msg = f"Camera Error: {str(e)}"
            print(f"❌ {error_msg}")
            self.status_label.config(text=f"❌ {error_msg}")
            self.camera_status.config(text="📹 Camera: ERROR", fg="red")
            
            if self.cap:
                self.cap.release()
            
            messagebox.showerror("Camera Error", f"Cannot start camera:\n{str(e)}\n\nPlease check:\n- Camera is connected\n- No other app is using camera\n- Camera permissions granted")
    
    def stop_camera(self):
        """Stop camera"""
        print("🔴 Stopping camera...")
        self.camera_running = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.camera_status.config(text="📹 Camera: OFF", fg="red")
        self.status_label.config(text="🔴 Camera stopped")
        
        # Show stopped message
        self.camera_display.config(image="", text="📷 CAMERA STOPPED\n\nClick 'START CAMERA' to resume")
        
        print("✅ Camera stopped")
    
    def update_video_feed(self):
        """Update video feed with face recognition"""
        if not self.camera_running or not self.cap:
            return
        
        try:
            ret, frame = self.cap.read()
            if not ret:
                print("⚠️ Failed to read frame")
                return
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process face recognition
            frame = self.process_faces(frame)
            
            # Convert to RGB for Tkinter
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Resize to fit display
            frame_pil = Image.fromarray(frame_rgb)
            frame_pil = frame_pil.resize((700, 500), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(frame_pil)
            
            # Update display
            self.camera_display.configure(image=photo, text="")
            self.camera_display.image = photo  # Keep a reference
            
        except Exception as e:
            print(f"⚠️ Error in video feed: {e}")
        
        # Schedule next update
        if self.camera_running:
            self.root.after(33, self.update_video_feed)  # ~30 FPS
    
    def process_faces(self, frame):
        """Process face recognition on frame"""
        try:
            # Resize for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Find faces
            face_locations = face_recognition.face_locations(rgb_small_frame, model="hog")
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            # Store for manual adding
            self.current_face_encodings = face_encodings
            
            # Process each face
            for face_encoding, face_location in zip(face_encodings, face_locations):
                # Scale back up face locations
                top, right, bottom, left = face_location
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                # Check if face matches known faces
                name = "Unknown"
                roll = ""
                color = (0, 0, 255)  # Red for unknown
                
                if len(self.known_face_encodings) > 0:
                    matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding, tolerance=0.6)
                    
                    if True in matches:
                        face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                        best_match_index = np.argmin(face_distances)
                        
                        if matches[best_match_index]:
                            name = self.known_face_names[best_match_index]
                            roll = self.known_face_rolls[best_match_index]
                            color = (0, 255, 0)  # Green for known
                            
                            # Mark attendance (with delay to avoid spam)
                            if not hasattr(self, 'last_attendance_time'):
                                self.last_attendance_time = {}
                            
                            current_time = time.time()
                            if name not in self.last_attendance_time or \
                               current_time - self.last_attendance_time[name] > 5:  # 5 second delay
                                self.mark_attendance(name, roll)
                                self.last_attendance_time[name] = current_time
                
                # Draw rectangle around face
                cv2.rectangle(frame, (left, top), (right, bottom), color, 3)
                
                # Draw label background
                cv2.rectangle(frame, (left, bottom - 40), (right, bottom), color, cv2.FILLED)
                
                # Draw text
                display_text = f"{name} ({roll})" if roll else name
                cv2.putText(frame, display_text, (left + 6, bottom - 10), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)
                
                # Add instruction for unknown faces
                if name == "Unknown":
                    cv2.putText(frame, "Click 'Add Student' to enroll", (left, top - 10), 
                               cv2.FONT_HERSHEY_DUPLEX, 0.6, (0, 0, 255), 1)
        
        except Exception as e:
            print(f"⚠️ Error processing faces: {e}")
        
        return frame
    
    def add_student_dialog(self):
        """Add student dialog"""
        if not self.camera_running:
            messagebox.showinfo("Info", "Please start the camera first!")
            return
        
        if not self.current_face_encodings:
            messagebox.showinfo("Info", "No face detected! Please ensure a face is visible.")
            return
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Add New Student")
        dialog.geometry("400x250")
        dialog.grab_set()
        dialog.lift()
        
        tk.Label(dialog, text="👤 Student Name:", font=("Arial", 12)).pack(pady=10)
        name_entry = tk.Entry(dialog, width=30, font=("Arial", 12))
        name_entry.pack(pady=5)
        
        tk.Label(dialog, text="🎓 Roll Number:", font=("Arial", 12)).pack(pady=10)
        roll_entry = tk.Entry(dialog, width=30, font=("Arial", 12))
        roll_entry.pack(pady=5)
        
        def save():
            name = name_entry.get().strip()
            roll = roll_entry.get().strip()
            
            if name and roll:
                self.known_face_encodings.append(self.current_face_encodings[0])
                self.known_face_names.append(name)
                self.known_face_rolls.append(roll)
                self.save_student_data()
                
                messagebox.showinfo("Success", f"Student {name} ({roll}) added!")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Please enter both name and roll number")
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="💾 Save", command=save, 
                 bg="green", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="❌ Cancel", command=dialog.destroy, 
                 bg="red", fg="white", font=("Arial", 12)).pack(side=tk.LEFT, padx=10)
        
        name_entry.focus()
    
    def show_students(self):
        """Show enrolled students"""
        window = tk.Toplevel(self.root)
        window.title("👥 Enrolled Students")
        window.geometry("400x300")
        window.lift()
        
        tk.Label(window, text="👥 Enrolled Students", font=("Arial", 16, "bold")).pack(pady=20)
        
        if not self.known_face_names:
            tk.Label(window, text="No students enrolled yet.", font=("Arial", 12)).pack(pady=50)
        else:
            for i, name in enumerate(self.known_face_names):
                tk.Label(window, text=f"{name} (Roll: {self.known_face_rolls[i]})", 
                        font=("Arial", 11)).pack(pady=5)
    
    def show_attendance(self):
        """Show attendance records"""
        try:
            df = pd.read_csv(self.attendance_file)
            
            window = tk.Toplevel(self.root)
            window.title("📊 Attendance Records")
            window.geometry("600x400")
            window.lift()
            
            tk.Label(window, text="📊 Attendance Records", font=("Arial", 16, "bold")).pack(pady=20)
            
            # Create text widget with scrollbar
            text_frame = tk.Frame(window)
            text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
            
            text_widget = tk.Text(text_frame, font=("Courier", 10))
            scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
            text_widget.config(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Add data
            text_widget.insert(tk.END, "Name\t\tRoll\tDate\t\tTime\n")
            text_widget.insert(tk.END, "-" * 50 + "\n")
            
            for _, row in df.iterrows():
                text_widget.insert(tk.END, f"{row['Name']}\t\t{row['Roll']}\t{row['Date']}\t{row['Time']}\n")
            
            text_widget.config(state=tk.DISABLED)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error reading attendance: {e}")
    
    def run(self):
        """Start the application"""
        def on_closing():
            self.stop_camera()
            self.root.destroy()
            print("👋 Application closed")
        
        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    print("🚀 Starting Fixed Camera GUI...")
    app = FixedCameraGUI()
    app.run()
