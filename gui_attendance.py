#!/usr/bin/env python3
"""
Working GUI Attendance System - Fixed for macOS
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
import threading
import time

class WorkingAttendanceGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎓 Attendance System")
        self.root.geometry("1000x700")
        
        # Make window visible and bring to front
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after_idle(self.root.attributes, '-topmost', False)
        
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
        
        print("🎉 GUI Attendance System Started!")
        print(f"📚 Students loaded: {len(self.known_face_names)}")
        
        # Focus the window
        self.root.focus_force()
    
    def setup_gui(self):
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(main_frame, text="🎓 Automatic Attendance System", 
                              font=("Arial", 20, "bold"), fg="darkblue")
        title_label.pack(pady=(0, 20))
        
        # Content area
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Camera
        camera_panel = ttk.LabelFrame(content_frame, text="📹 Camera Feed", padding="10")
        camera_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.camera_label = tk.Label(camera_panel, 
                                    text="📷 Camera Preview\n\nClick 'Start Camera' to begin\nface detection and recognition",
                                    font=("Arial", 14), 
                                    bg="lightgray", 
                                    width=50, height=20)
        self.camera_label.pack(expand=True)
        
        # Right panel - Controls
        control_panel = ttk.LabelFrame(content_frame, text="🎮 Controls", padding="15")
        control_panel.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Camera controls
        tk.Label(control_panel, text="📹 Camera", font=("Arial", 14, "bold")).pack(pady=(0, 10))
        
        self.start_btn = tk.Button(control_panel, text="🟢 Start Camera", 
                                  command=self.start_camera, 
                                  font=("Arial", 12), 
                                  bg="lightgreen", 
                                  width=18)
        self.start_btn.pack(pady=5)
        
        self.stop_btn = tk.Button(control_panel, text="🔴 Stop Camera", 
                                 command=self.stop_camera, 
                                 font=("Arial", 12), 
                                 bg="lightcoral", 
                                 width=18, 
                                 state=tk.DISABLED)
        self.stop_btn.pack(pady=5)
        
        # Separator
        ttk.Separator(control_panel, orient='horizontal').pack(fill=tk.X, pady=20)
        
        # Student management
        tk.Label(control_panel, text="👥 Students", font=("Arial", 14, "bold")).pack(pady=(0, 10))
        
        self.add_btn = tk.Button(control_panel, text="➕ Add Student", 
                                command=self.add_student_dialog, 
                                font=("Arial", 12), 
                                bg="lightblue", 
                                width=18)
        self.add_btn.pack(pady=5)
        
        self.students_btn = tk.Button(control_panel, text="📋 View Students", 
                                     command=self.show_students, 
                                     font=("Arial", 12), 
                                     bg="lightyellow", 
                                     width=18)
        self.students_btn.pack(pady=5)
        
        # Separator
        ttk.Separator(control_panel, orient='horizontal').pack(fill=tk.X, pady=20)
        
        # Attendance management
        tk.Label(control_panel, text="📊 Attendance", font=("Arial", 14, "bold")).pack(pady=(0, 10))
        
        tk.Button(control_panel, text="📈 View Records", 
                 command=self.show_attendance, 
                 font=("Arial", 12), 
                 bg="lightsteelblue", 
                 width=18).pack(pady=5)
        
        tk.Button(control_panel, text="💾 Export CSV", 
                 command=self.export_attendance, 
                 font=("Arial", 12), 
                 bg="lightcyan", 
                 width=18).pack(pady=5)
        
        # Status area
        status_frame = ttk.LabelFrame(main_frame, text="📋 Status", padding="10")
        status_frame.pack(fill=tk.X, pady=(20, 0))
        
        status_content = ttk.Frame(status_frame)
        status_content.pack(fill=tk.X)
        
        self.status_label = tk.Label(status_content, text="🟡 Ready - Click 'Start Camera' to begin", 
                                    font=("Arial", 12), anchor="w")
        self.status_label.pack(side=tk.LEFT)
        
        self.time_label = tk.Label(status_content, text="", font=("Arial", 12), anchor="e")
        self.time_label.pack(side=tk.RIGHT)
        
        # Update time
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
                self.status_label.config(text=f"✅ Attendance marked: {name} at {time_str}")
                return True
            else:
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv(self.attendance_file, index=False)
                self.status_label.config(text=f"🔄 Updated: {name} at {time_str}")
                return True
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
            return False
    
    def start_camera(self):
        """Start the camera feed"""
        try:
            self.status_label.config(text="🔄 Starting camera...")
            self.cap = cv2.VideoCapture(0)
            
            time.sleep(1)  # Give camera time to initialize
            
            if self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    self.camera_running = True
                    self.start_btn.config(state=tk.DISABLED)
                    self.stop_btn.config(state=tk.NORMAL)
                    self.status_label.config(text="🟢 Camera started - Looking for faces...")
                    self.update_camera()
                    print("📹 Camera started successfully!")
                else:
                    self.cap.release()
                    self.status_label.config(text="❌ Cannot read from camera")
                    messagebox.showerror("Camera Error", "Camera detected but cannot read frames.")
            else:
                self.status_label.config(text="❌ Cannot access camera")
                messagebox.showerror("Camera Error", "Cannot access camera. Please check permissions.")
        except Exception as e:
            self.status_label.config(text=f"❌ Camera error: {str(e)}")
            messagebox.showerror("Error", f"Camera error: {str(e)}")
    
    def stop_camera(self):
        """Stop the camera feed"""
        self.camera_running = False
        if self.cap:
            self.cap.release()
        
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.camera_label.config(image="", 
                                text="📷 Camera Stopped\n\nClick 'Start Camera' to resume\nface detection")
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
                                
                                # Mark attendance (but not too frequently)
                                if hasattr(self, 'last_attendance_time'):
                                    if time.time() - self.last_attendance_time > 2:  # 2 second delay
                                        self.mark_attendance(name, roll)
                                        self.last_attendance_time = time.time()
                                else:
                                    self.mark_attendance(name, roll)
                                    self.last_attendance_time = time.time()
                        
                        # Draw rectangle and label
                        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                        cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                        
                        display_text = f"{name} ({roll})" if roll else name
                        cv2.putText(frame, display_text, (left + 6, bottom - 6), 
                                   cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                        
                        # If unknown face, show instruction
                        if name == "Unknown":
                            cv2.putText(frame, "Click 'Add Student' to enroll", (left, top - 10), 
                                       cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 0, 255), 1)
                    
                    # Convert frame to PhotoImage for Tkinter
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_pil = Image.fromarray(frame_rgb)
                    frame_pil = frame_pil.resize((640, 480), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(frame_pil)
                    
                    # Update the label
                    self.camera_label.configure(image=photo, text="")
                    self.camera_label.image = photo
                    
                except Exception as e:
                    print(f"⚠️ Error processing frame: {e}")
                    # Still show the raw frame
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    frame_pil = Image.fromarray(frame_rgb)
                    frame_pil = frame_pil.resize((640, 480), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(frame_pil)
                    self.camera_label.configure(image=photo, text="")
                    self.camera_label.image = photo
            
            # Schedule next update
            self.root.after(50, self.update_camera)
    
    def add_student_dialog(self):
        """Add a student with face encoding"""
        if not self.camera_running:
            messagebox.showinfo("Info", "Please start the camera first to capture a face for enrollment.")
            return
        
        if not hasattr(self, 'current_face_encodings') or not self.current_face_encodings:
            messagebox.showinfo("Info", "No face detected. Please ensure a face is visible in the camera.")
            return
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Add New Student")
        dialog.geometry("400x300")
        dialog.grab_set()
        dialog.transient(self.root)
        dialog.lift()
        
        main_frame = tk.Frame(dialog, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="👤 Student Name:", font=("Arial", 12)).pack(pady=10)
        name_entry = tk.Entry(main_frame, width=30, font=("Arial", 11))
        name_entry.pack(pady=5)
        
        tk.Label(main_frame, text="🎓 Roll Number:", font=("Arial", 12)).pack(pady=10)
        roll_entry = tk.Entry(main_frame, width=30, font=("Arial", 11))
        roll_entry.pack(pady=5)
        
        result = {'success': False}
        
        def save_student():
            name = name_entry.get().strip()
            roll = roll_entry.get().strip()
            
            if name and roll:
                # Use the first face encoding found
                face_encoding = self.current_face_encodings[0]
                self.known_face_encodings.append(face_encoding)
                self.known_face_names.append(name)
                self.known_face_rolls.append(roll)
                self.save_student_data()
                
                result['success'] = True
                self.status_label.config(text=f"✅ Added student: {name} ({roll})")
                messagebox.showinfo("Success", f"Student {name} ({roll}) added successfully!")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Please enter both name and roll number")
        
        def cancel():
            dialog.destroy()
        
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=30)
        
        tk.Button(button_frame, text="💾 Save", command=save_student, 
                 font=("Arial", 12), bg="lightgreen").pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="❌ Cancel", command=cancel, 
                 font=("Arial", 12), bg="lightcoral").pack(side=tk.LEFT, padx=10)
        
        name_entry.focus()
    
    def show_students(self):
        """Show list of enrolled students"""
        student_window = tk.Toplevel(self.root)
        student_window.title("👥 Enrolled Students")
        student_window.geometry("500x400")
        student_window.lift()
        
        main_frame = tk.Frame(student_window, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="👥 Enrolled Students", 
                font=("Arial", 16, "bold")).pack(pady=(0, 20))
        
        if not self.known_face_names:
            tk.Label(main_frame, text="No students enrolled yet.", 
                    font=("Arial", 12)).pack(pady=50)
        else:
            # Create listbox with scrollbar
            frame = tk.Frame(main_frame)
            frame.pack(fill=tk.BOTH, expand=True)
            
            scrollbar = tk.Scrollbar(frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("Arial", 11))
            for i, name in enumerate(self.known_face_names):
                listbox.insert(tk.END, f"{name} (Roll: {self.known_face_rolls[i]})")
            
            listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.config(command=listbox.yview)
            
            tk.Label(main_frame, text=f"Total Students: {len(self.known_face_names)}", 
                    font=("Arial", 12, "bold")).pack(pady=(20, 0))
    
    def show_attendance(self):
        """Show attendance records"""
        try:
            df = pd.read_csv(self.attendance_file)
            
            attendance_window = tk.Toplevel(self.root)
            attendance_window.title("📊 Attendance Records")
            attendance_window.geometry("700x500")
            attendance_window.lift()
            
            main_frame = tk.Frame(attendance_window, padx=20, pady=20)
            main_frame.pack(fill=tk.BOTH, expand=True)
            
            tk.Label(main_frame, text="📊 Attendance Records", 
                    font=("Arial", 16, "bold")).pack(pady=(0, 20))
            
            # Create treeview
            tree_frame = tk.Frame(main_frame)
            tree_frame.pack(fill=tk.BOTH, expand=True)
            
            tree = ttk.Treeview(tree_frame, columns=('Name', 'Roll', 'Date', 'Time'), show='headings')
            tree.heading('Name', text='👤 Name')
            tree.heading('Roll', text='🎓 Roll')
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
            
            tk.Label(main_frame, text=f"Total Records: {len(df)}", 
                    font=("Arial", 12, "bold")).pack(pady=(20, 0))
            
        except Exception as e:
            messagebox.showerror("Error", f"Error reading attendance: {e}")
    
    def export_attendance(self):
        """Export attendance to CSV"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            export_filename = f"attendance_export_{timestamp}.csv"
            
            df = pd.read_csv(self.attendance_file)
            df.to_csv(export_filename, index=False)
            
            messagebox.showinfo("Success", f"✅ Attendance exported to:\n{export_filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error exporting attendance: {e}")
    
    def run(self):
        """Start the application"""
        def on_closing():
            self.stop_camera()
            self.root.destroy()
            print("👋 Attendance System closed")
        
        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Show the window
        self.root.deiconify()
        self.root.mainloop()

if __name__ == "__main__":
    print("🚀 Starting GUI Attendance System...")
    app = WorkingAttendanceGUI()
    app.run()
