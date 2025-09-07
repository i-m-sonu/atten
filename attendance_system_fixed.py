#!/usr/bin/env python3
"""
Fixed Attendance System with better macOS compatibility
"""

import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import cv2
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import face_recognition
import numpy as np
import pandas as pd
from datetime import datetime
from PIL import Image, ImageTk
import json

class AttendanceSystemFixed:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎓 Automatic Attendance System")
        self.root.geometry("1000x700")
        
        # Bring window to front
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
        
        # Data files
        self.students_file = "students_data.json"
        self.attendance_file = "attendance.csv"
        
        # Load existing data
        self.load_student_data()
        self.setup_attendance_file()
        
        # Create GUI
        self.setup_gui()
        
        print("✅ Attendance System GUI Created!")
        print("📋 Instructions:")
        print("   1. Click 'Start Camera' to begin")
        print("   2. Green box = Known student (auto attendance)")
        print("   3. Red box = Unknown person")
        print("   4. Click 'Add New Student' to enroll unknown faces")
    
    def setup_gui(self):
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_frame = ttk.Frame(main_container)
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = ttk.Label(title_frame, text="🎓 Automatic Attendance System", 
                               font=("Arial", 18, "bold"))
        title_label.pack()
        
        # Main content area
        content_frame = ttk.Frame(main_container)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left side - Camera
        camera_frame = ttk.LabelFrame(content_frame, text="📹 Live Camera Feed", padding="10")
        camera_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.camera_label = ttk.Label(camera_frame, text="Camera feed will appear here\n\nClick 'Start Camera' to begin", 
                                     font=("Arial", 12), anchor="center")
        self.camera_label.pack(expand=True)
        
        # Right side - Controls
        control_frame = ttk.LabelFrame(content_frame, text="🎮 Controls", padding="10")
        control_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Camera controls
        ttk.Label(control_frame, text="Camera Controls:", font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        self.start_btn = ttk.Button(control_frame, text="🟢 Start Camera", 
                                   command=self.start_camera, width=20)
        self.start_btn.pack(pady=5)
        
        self.stop_btn = ttk.Button(control_frame, text="🔴 Stop Camera", 
                                  command=self.stop_camera, width=20)
        self.stop_btn.pack(pady=5)
        
        # Student management
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=20)
        ttk.Label(control_frame, text="Student Management:", font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        self.add_btn = ttk.Button(control_frame, text="➕ Add New Student", 
                                 command=self.manual_add_student, width=20)
        self.add_btn.pack(pady=5)
        
        # Attendance management
        ttk.Separator(control_frame, orient='horizontal').pack(fill=tk.X, pady=20)
        ttk.Label(control_frame, text="Attendance:", font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        ttk.Button(control_frame, text="📊 View Attendance", 
                  command=self.show_attendance, width=20).pack(pady=5)
        
        ttk.Button(control_frame, text="💾 Export Attendance", 
                  command=self.export_attendance, width=20).pack(pady=5)
        
        # Status area
        status_frame = ttk.LabelFrame(main_container, text="📋 Status", padding="10")
        status_frame.pack(fill=tk.X, pady=(20, 0))
        
        status_content = ttk.Frame(status_frame)
        status_content.pack(fill=tk.X)
        
        self.status_label = ttk.Label(status_content, text="🟡 Ready to start camera...", 
                                     font=("Arial", 11))
        self.status_label.pack(side=tk.LEFT)
        
        self.time_label = ttk.Label(status_content, text="", font=("Arial", 11))
        self.time_label.pack(side=tk.RIGHT)
        
        # Update time
        self.update_time()
    
    def update_time(self):
        current_time = datetime.now().strftime("🕐 %Y-%m-%d %H:%M:%S")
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
                print(f"📚 Loaded {len(self.known_face_names)} students from database")
            except Exception as e:
                print(f"❌ Error loading student data: {e}")
        else:
            print("📝 No existing student data found - starting fresh")
    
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
        print(f"💾 Saved {len(data)} students to database")
    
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
                # Mark new attendance
                new_record = pd.DataFrame({
                    'Name': [name],
                    'Roll': [roll],
                    'Date': [date_str],
                    'Time': [time_str]
                })
                df = pd.concat([df, new_record], ignore_index=True)
                df.to_csv(self.attendance_file, index=False)
                self.status_label.config(text=f"✅ Attendance marked for {name} at {time_str}")
                return True
            else:
                # Update existing attendance with latest time
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv(self.attendance_file, index=False)
                self.status_label.config(text=f"🔄 Attendance updated for {name} at {time_str}")
                return True
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
            return False
    
    def add_new_student(self, face_encoding):
        """Add a new student to the database"""
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Add New Student")
        dialog.geometry("400x250")
        dialog.grab_set()
        dialog.transient(self.root)
        
        # Center the dialog
        dialog.lift()
        
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="👤 Student Name:", font=("Arial", 12)).grid(row=0, column=0, sticky=tk.W, pady=10)
        name_entry = ttk.Entry(main_frame, width=25, font=("Arial", 11))
        name_entry.grid(row=0, column=1, padx=(10, 0), pady=10)
        
        ttk.Label(main_frame, text="🎓 Roll Number:", font=("Arial", 12)).grid(row=1, column=0, sticky=tk.W, pady=10)
        roll_entry = ttk.Entry(main_frame, width=25, font=("Arial", 11))
        roll_entry.grid(row=1, column=1, padx=(10, 0), pady=10)
        
        result = {'name': None, 'roll': None}
        
        def save_student():
            name = name_entry.get().strip()
            roll = roll_entry.get().strip()
            
            if name and roll:
                result['name'] = name
                result['roll'] = roll
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Please enter both name and roll number")
        
        def cancel():
            dialog.destroy()
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=30)
        
        ttk.Button(button_frame, text="💾 Save Student", command=save_student).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="❌ Cancel", command=cancel).pack(side=tk.LEFT, padx=10)
        
        name_entry.focus()
        self.root.wait_window(dialog)
        
        if result['name'] and result['roll']:
            self.known_face_encodings.append(face_encoding)
            self.known_face_names.append(result['name'])
            self.known_face_rolls.append(result['roll'])
            self.save_student_data()
            self.status_label.config(text=f"✅ Added new student: {result['name']} ({result['roll']})")
            return True
        
        return False
    
    def manual_add_student(self):
        """Manually add a student when face is visible"""
        if self.camera_running and hasattr(self, 'current_face_encodings') and self.current_face_encodings:
            self.add_new_student(self.current_face_encodings[0])
        else:
            messagebox.showinfo("Info", "Please start the camera and ensure a face is visible before adding a student.")
    
    def start_camera(self):
        """Start the camera feed"""
        if not self.camera_running:
            try:
                self.status_label.config(text="🔄 Starting camera...")
                self.cap = cv2.VideoCapture(0)
                
                import time
                time.sleep(1)
                
                if self.cap.isOpened():
                    ret, frame = self.cap.read()
                    if ret:
                        self.camera_running = True
                        self.start_btn.config(state='disabled')
                        self.stop_btn.config(state='normal')
                        self.update_camera()
                        self.status_label.config(text="🟢 Camera started successfully")
                        print("📹 Camera started successfully!")
                    else:
                        self.cap.release()
                        self.status_label.config(text="❌ Cannot read camera frames")
                        messagebox.showerror("Camera Error", "Camera detected but cannot read frames. Please check camera permissions.")
                else:
                    self.status_label.config(text="❌ Cannot access camera")
                    messagebox.showerror("Camera Error", "Cannot access camera. Please check camera permissions in System Preferences.")
            except Exception as e:
                self.status_label.config(text=f"❌ Camera error: {str(e)}")
                messagebox.showerror("Error", f"Camera initialization failed: {str(e)}")
    
    def stop_camera(self):
        """Stop the camera feed"""
        self.camera_running = False
        if self.cap:
            self.cap.release()
        
        self.start_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.camera_label.config(image="", text="Camera stopped\n\nClick 'Start Camera' to begin again")
        self.status_label.config(text="🔴 Camera stopped")
        print("🔴 Camera stopped")
    
    def update_camera(self):
        """Update camera feed and process face recognition"""
        if self.camera_running and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                try:
                    # Flip frame horizontally for mirror effect
                    frame = cv2.flip(frame, 1)
                    
                    # Resize frame for faster processing
                    small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                    rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
                    
                    # Find faces in the current frame
                    face_locations = face_recognition.face_locations(rgb_small_frame)
                    face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
                    
                    # Store current face encodings for manual adding
                    self.current_face_encodings = face_encodings
                    
                    # Process each face found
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
                        
                        # Find the best match
                        if True in matches:
                            face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
                            best_match_index = np.argmin(face_distances)
                            
                            if matches[best_match_index]:
                                name = self.known_face_names[best_match_index]
                                roll = self.known_face_rolls[best_match_index]
                                color = (0, 255, 0)  # Green for known
                                
                                # Mark attendance
                                self.mark_attendance(name, roll)
                        
                        # Draw rectangle and label
                        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                        
                        display_text = f"{name} ({roll})" if roll else name
                        cv2.putText(frame, display_text, (left + 6, bottom - 6), 
                                   cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                        
                        # If unknown face, show instruction
                        if name == "Unknown":
                            cv2.putText(frame, "Click 'Add New Student' to enroll", (left, top - 10), 
                                       cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 0, 255), 1)
                    
                    # Convert frame to PhotoImage for Tkinter
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_pil = Image.fromarray(frame_rgb)
                    frame_pil = frame_pil.resize((600, 450), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(frame_pil)
                    
                    # Update the label
                    self.camera_label.configure(image=photo, text="")
                    self.camera_label.image = photo
                    
                except Exception as e:
                    print(f"⚠️ Error processing frame: {e}")
                    # Still show the raw frame even if face recognition fails
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_pil = Image.fromarray(frame_rgb)
                    frame_pil = frame_pil.resize((600, 450), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(frame_pil)
                    self.camera_label.configure(image=photo, text="")
                    self.camera_label.image = photo
            
            # Schedule next update
            self.root.after(30, self.update_camera)
    
    def show_attendance(self):
        """Show attendance records in a new window"""
        try:
            df = pd.read_csv(self.attendance_file)
            
            attendance_window = tk.Toplevel(self.root)
            attendance_window.title("📊 Attendance Records")
            attendance_window.geometry("700x500")
            attendance_window.lift()
            
            main_frame = ttk.Frame(attendance_window, padding="10")
            main_frame.pack(fill=tk.BOTH, expand=True)
            
            ttk.Label(main_frame, text="📊 Attendance Records", 
                     font=("Arial", 16, "bold")).pack(pady=(0, 20))
            
            # Create treeview with scrollbar
            tree_frame = ttk.Frame(main_frame)
            tree_frame.pack(fill=tk.BOTH, expand=True)
            
            tree = ttk.Treeview(tree_frame, columns=('Name', 'Roll', 'Date', 'Time'), show='headings')
            tree.heading('Name', text='👤 Name')
            tree.heading('Roll', text='🎓 Roll Number')
            tree.heading('Date', text='📅 Date')
            tree.heading('Time', text='🕐 Time')
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Add data
            for index, row in df.iterrows():
                tree.insert('', 'end', values=(row['Name'], row['Roll'], row['Date'], row['Time']))
            
            ttk.Label(main_frame, text=f"Total Records: {len(df)}", 
                     font=("Arial", 12)).pack(pady=(20, 0))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error reading attendance file: {e}")
    
    def export_attendance(self):
        """Export attendance to a new CSV file with timestamp"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            export_filename = f"attendance_export_{timestamp}.csv"
            
            df = pd.read_csv(self.attendance_file)
            df.to_csv(export_filename, index=False)
            
            messagebox.showinfo("Success", f"✅ Attendance exported to {export_filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting attendance: {e}")
    
    def run(self):
        """Start the application"""
        def on_closing():
            self.stop_camera()
            self.root.destroy()
            print("👋 Attendance System closed")
        
        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    print("🚀 Starting Attendance System...")
    app = AttendanceSystemFixed()
    app.run()
