#!/usr/bin/env python3
"""
Complete Working Attendance System - All Issues Fixed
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

class WorkingAttendanceSystem:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎓 Complete Attendance System")
        self.root.geometry("1200x800")
        self.root.configure(bg='white')
        
        # Force window to be visible
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after(1000, lambda: self.root.attributes('-topmost', False))
        
        # Initialize all variables
        self.cap = None
        self.camera_running = False
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_rolls = []
        self.current_face_encodings = []
        self.last_attendance_time = {}
        
        # File paths
        self.students_file = "students_data.json"
        self.attendance_file = "attendance.csv"
        
        # Load existing data
        self.load_student_data()
        self.setup_attendance_file()
        
        # Create GUI
        self.create_gui()
        
        print("🎉 COMPLETE ATTENDANCE SYSTEM READY!")
        print(f"📚 Students loaded: {len(self.known_face_names)}")
        
        # Focus window
        self.root.focus_force()
    
    def create_gui(self):
        """Create the complete GUI"""
        # Main container
        main_frame = tk.Frame(self.root, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        title_label = tk.Label(main_frame, 
                              text="🎓 AUTOMATIC ATTENDANCE SYSTEM", 
                              font=("Arial", 22, "bold"), 
                              fg="navy", bg='white')
        title_label.pack(pady=(0, 20))
        
        # Main content area
        content_frame = tk.Frame(main_frame, bg='white')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Camera
        camera_panel = tk.LabelFrame(content_frame, 
                                    text="📹 Live Camera Feed", 
                                    font=("Arial", 14, "bold"),
                                    bg='white', fg='navy',
                                    padx=10, pady=10)
        camera_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))
        
        # Camera display
        self.camera_label = tk.Label(camera_panel, 
                                    text="📷 CAMERA READY\n\nClick 'START CAMERA' to begin\nface detection and attendance tracking", 
                                    font=("Arial", 14, "bold"),
                                    bg="black", fg="white",
                                    width=60, height=25)
        self.camera_label.pack(expand=True, padx=10, pady=10)
        
        # Right panel - Controls
        control_panel = tk.LabelFrame(content_frame, 
                                     text="🎮 System Controls", 
                                     font=("Arial", 14, "bold"),
                                     bg='white', fg='navy',
                                     padx=15, pady=15)
        control_panel.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Camera controls section
        cam_frame = tk.LabelFrame(control_panel, text="📹 Camera", bg='white', font=("Arial", 12, "bold"))
        cam_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.start_btn = tk.Button(cam_frame, 
                                  text="🟢 START CAMERA", 
                                  command=self.start_camera,
                                  font=("Arial", 12, "bold"),
                                  bg="green", fg="white",
                                  width=18, height=2)
        self.start_btn.pack(pady=5)
        
        self.stop_btn = tk.Button(cam_frame, 
                                 text="🔴 STOP CAMERA", 
                                 command=self.stop_camera,
                                 font=("Arial", 12, "bold"),
                                 bg="red", fg="white",
                                 width=18, height=2,
                                 state=tk.DISABLED)
        self.stop_btn.pack(pady=5)
        
        # Student management section
        student_frame = tk.LabelFrame(control_panel, text="👥 Students", bg='white', font=("Arial", 12, "bold"))
        student_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Button(student_frame, 
                 text="➕ Add New Student", 
                 command=self.add_student_dialog,
                 font=("Arial", 11, "bold"),
                 bg="dodgerblue", fg="white",
                 width=18).pack(pady=3)
        
        tk.Button(student_frame, 
                 text="📋 View All Students", 
                 command=self.show_students,
                 font=("Arial", 11, "bold"),
                 bg="orange", fg="white",
                 width=18).pack(pady=3)
        
        # Attendance section
        attendance_frame = tk.LabelFrame(control_panel, text="📊 Attendance", bg='white', font=("Arial", 12, "bold"))
        attendance_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Button(attendance_frame, 
                 text="📈 View Records", 
                 command=self.show_attendance,
                 font=("Arial", 11, "bold"),
                 bg="purple", fg="white",
                 width=18).pack(pady=3)
        
        tk.Button(attendance_frame, 
                 text="💾 Export to CSV", 
                 command=self.export_attendance,
                 font=("Arial", 11, "bold"),
                 bg="teal", fg="white",
                 width=18).pack(pady=3)
        
        # Camera status
        status_frame = tk.LabelFrame(control_panel, text="📊 Status", bg='white', font=("Arial", 12, "bold"))
        status_frame.pack(fill=tk.X)
        
        self.camera_status = tk.Label(status_frame, 
                                     text="📹 Camera: OFF", 
                                     font=("Arial", 11, "bold"),
                                     bg='white', fg="red")
        self.camera_status.pack(pady=5)
        
        self.student_count = tk.Label(status_frame, 
                                     text=f"👥 Students: {len(self.known_face_names)}", 
                                     font=("Arial", 11),
                                     bg='white', fg="blue")
        self.student_count.pack(pady=2)
        
        # Bottom status bar
        bottom_frame = tk.Frame(main_frame, bg='lightgray', height=60)
        bottom_frame.pack(fill=tk.X, pady=(20, 0))
        bottom_frame.pack_propagate(False)
        
        self.status_label = tk.Label(bottom_frame, 
                                    text="🟡 System Ready - Click 'START CAMERA' to begin attendance tracking", 
                                    font=("Arial", 12, "bold"),
                                    bg='lightgray', fg='navy',
                                    anchor="w")
        self.status_label.pack(side=tk.LEFT, padx=15, pady=15)
        
        self.time_label = tk.Label(bottom_frame, 
                                  text="", 
                                  font=("Arial", 12, "bold"),
                                  bg='lightgray', fg='darkgreen',
                                  anchor="e")
        self.time_label.pack(side=tk.RIGHT, padx=15, pady=15)
        
        # Start time updates
        self.update_time()
    
    def update_time(self):
        """Update current time display"""
        current_time = datetime.now().strftime("🕐 %H:%M:%S - %Y-%m-%d")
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
            print("📝 No existing student data - starting fresh")
    
    def save_student_data(self):
        """Save student data to JSON file"""
        try:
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
        except Exception as e:
            print(f"❌ Error saving student data: {e}")
    
    def setup_attendance_file(self):
        """Create attendance CSV file if it doesn't exist"""
        if not os.path.exists(self.attendance_file):
            df = pd.DataFrame(columns=['Name', 'Roll', 'Date', 'Time'])
            df.to_csv(self.attendance_file, index=False)
            print("📄 Created new attendance file")
    
    def mark_attendance(self, name, roll):
        """Mark attendance for a student"""
        try:
            now = datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H:%M:%S")
            
            # Read existing attendance
            df = pd.read_csv(self.attendance_file)
            today_attendance = df[(df['Name'] == name) & (df['Date'] == date_str)]
            
            if today_attendance.empty:
                # New attendance record
                new_record = pd.DataFrame({
                    'Name': [name],
                    'Roll': [roll],
                    'Date': [date_str],
                    'Time': [time_str]
                })
                df = pd.concat([df, new_record], ignore_index=True)
                df.to_csv(self.attendance_file, index=False)
                self.status_label.config(text=f"✅ NEW ATTENDANCE: {name} ({roll}) marked at {time_str}")
                print(f"✅ NEW: {name} attendance marked at {time_str}")
            else:
                # Update existing record with latest time
                df.loc[(df['Name'] == name) & (df['Date'] == date_str), 'Time'] = time_str
                df.to_csv(self.attendance_file, index=False)
                self.status_label.config(text=f"🔄 UPDATED: {name} ({roll}) seen at {time_str}")
                
        except Exception as e:
            print(f"❌ Error marking attendance: {e}")
    
    def start_camera(self):
        """Start camera with comprehensive error handling"""
        if self.camera_running:
            return
        
        try:
            print("🔄 Starting camera...")
            self.status_label.config(text="🔄 Initializing camera...")
            self.camera_status.config(text="📹 Camera: STARTING...", fg="orange")
            
            # Release any existing camera connection
            if self.cap:
                self.cap.release()
                time.sleep(1)
            
            # Initialize camera
            self.cap = cv2.VideoCapture(0)
            
            # Configure camera settings
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            # Wait for camera to initialize
            time.sleep(2)
            
            # Test camera
            if not self.cap.isOpened():
                raise Exception("Cannot open camera device")
            
            ret, test_frame = self.cap.read()
            if not ret:
                raise Exception("Cannot read frames from camera")
            
            # Success!
            self.camera_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.camera_status.config(text="📹 Camera: ACTIVE", fg="green")
            self.status_label.config(text="🟢 Camera started successfully - Face detection active")
            
            print("✅ Camera started successfully!")
            
            # Start video processing
            self.process_video()
            
        except Exception as e:
            error_msg = f"❌ Camera Error: {str(e)}"
            print(error_msg)
            self.status_label.config(text=error_msg)
            self.camera_status.config(text="📹 Camera: ERROR", fg="red")
            
            if self.cap:
                self.cap.release()
            
            messagebox.showerror("Camera Error", 
                               f"Failed to start camera:\n\n{str(e)}\n\n" +
                               "Please check:\n" +
                               "• Camera is connected\n" +
                               "• No other app is using camera\n" +
                               "• Camera permissions are granted")
    
    def stop_camera(self):
        """Stop camera"""
        print("🔴 Stopping camera...")
        self.camera_running = False
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.camera_status.config(text="📹 Camera: OFF", fg="red")
        self.status_label.config(text="🔴 Camera stopped")
        
        # Reset camera display
        self.camera_label.config(image="", 
                                text="📷 CAMERA STOPPED\n\nClick 'START CAMERA' to resume\nface detection")
        
        print("✅ Camera stopped successfully")
    
    def process_video(self):
        """Main video processing loop with face recognition"""
        if not self.camera_running or not self.cap:
            return
        
        try:
            ret, frame = self.cap.read()
            if not ret:
                print("⚠️ Failed to read frame")
                if self.camera_running:
                    self.root.after(100, self.process_video)
                return
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process face recognition
            processed_frame = self.detect_and_recognize_faces(frame)
            
            # Convert to RGB for display
            frame_rgb = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
            
            # Convert to PIL Image and resize
            pil_image = Image.fromarray(frame_rgb)
            pil_image = pil_image.resize((700, 525), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage for Tkinter
            photo = ImageTk.PhotoImage(pil_image)
            
            # Update display
            self.camera_label.configure(image=photo, text="")
            self.camera_label.image = photo  # Keep reference to prevent garbage collection
            
        except Exception as e:
            print(f"⚠️ Error in video processing: {e}")
        
        # Schedule next frame
        if self.camera_running:
            self.root.after(33, self.process_video)  # ~30 FPS
    
    def detect_and_recognize_faces(self, frame):
        """Detect and recognize faces in the frame"""
        try:
            # Resize frame for faster face recognition processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Find face locations and encodings
            face_locations = face_recognition.face_locations(rgb_small_frame, model="hog")
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            # Store current encodings for adding new students
            self.current_face_encodings = face_encodings
            
            # Process each detected face
            for face_encoding, face_location in zip(face_encodings, face_locations):
                # Scale back up face locations to original frame size
                top, right, bottom, left = face_location
                top *= 4
                right *= 4
                bottom *= 4
                left *= 4
                
                # Initialize as unknown
                name = "Unknown"
                roll = ""
                box_color = (0, 0, 255)  # Red for unknown
                
                # Check if face matches any known students
                if len(self.known_face_encodings) > 0:
                    matches = face_recognition.compare_faces(
                        self.known_face_encodings, face_encoding, tolerance=0.6)
                    
                    if True in matches:
                        # Find the best match
                        face_distances = face_recognition.face_distance(
                            self.known_face_encodings, face_encoding)
                        best_match_index = np.argmin(face_distances)
                        
                        if matches[best_match_index]:
                            name = self.known_face_names[best_match_index]
                            roll = self.known_face_rolls[best_match_index]
                            box_color = (0, 255, 0)  # Green for known
                            
                            # Mark attendance with throttling to avoid spam
                            current_time = time.time()
                            if (name not in self.last_attendance_time or 
                                current_time - self.last_attendance_time[name] > 5):
                                self.mark_attendance(name, roll)
                                self.last_attendance_time[name] = current_time
                
                # Draw rectangle around face
                cv2.rectangle(frame, (left, top), (right, bottom), box_color, 3)
                
                # Draw filled rectangle for text background
                cv2.rectangle(frame, (left, bottom - 40), (right, bottom), box_color, cv2.FILLED)
                
                # Add name and roll text
                display_text = f"{name} ({roll})" if roll else name
                cv2.putText(frame, display_text, (left + 6, bottom - 10), 
                           cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)
                
                # Add instruction for unknown faces
                if name == "Unknown":
                    cv2.putText(frame, "Click 'Add New Student' to enroll", (left, top - 10), 
                               cv2.FONT_HERSHEY_DUPLEX, 0.6, (0, 0, 255), 2)
        
        except Exception as e:
            print(f"⚠️ Error in face recognition: {e}")
        
        return frame
    
    def add_student_dialog(self):
        """Show dialog to add new student"""
        if not self.camera_running:
            messagebox.showinfo("Camera Required", 
                               "Please start the camera first to capture a face for enrollment.")
            return
        
        if not hasattr(self, 'current_face_encodings') or not self.current_face_encodings:
            messagebox.showinfo("No Face Detected", 
                               "No face detected in camera. Please ensure a face is clearly visible.")
            return
        
        # Create enrollment dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Enroll New Student")
        dialog.geometry("450x300")
        dialog.grab_set()
        dialog.transient(self.root)
        dialog.lift()
        dialog.configure(bg='white')
        
        # Dialog content
        main_frame = tk.Frame(dialog, bg='white', padx=30, pady=30)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="📝 Enroll New Student", 
                font=("Arial", 16, "bold"), fg="navy", bg='white').pack(pady=(0, 20))
        
        # Name input
        tk.Label(main_frame, text="👤 Student Name:", 
                font=("Arial", 12, "bold"), bg='white').pack(anchor="w", pady=(10, 5))
        name_entry = tk.Entry(main_frame, width=30, font=("Arial", 12))
        name_entry.pack(pady=(0, 10))
        
        # Roll input
        tk.Label(main_frame, text="🎓 Roll Number:", 
                font=("Arial", 12, "bold"), bg='white').pack(anchor="w", pady=(10, 5))
        roll_entry = tk.Entry(main_frame, width=30, font=("Arial", 12))
        roll_entry.pack(pady=(0, 20))
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=20)
        
        def save_student():
            name = name_entry.get().strip()
            roll = roll_entry.get().strip()
            
            if not name or not roll:
                messagebox.showerror("Invalid Input", "Please enter both name and roll number.")
                return
            
            # Check for duplicate roll numbers
            if roll in self.known_face_rolls:
                messagebox.showerror("Duplicate Roll", f"Roll number {roll} already exists!")
                return
            
            # Add student to database
            face_encoding = self.current_face_encodings[0]
            self.known_face_encodings.append(face_encoding)
            self.known_face_names.append(name)
            self.known_face_rolls.append(roll)
            
            # Save to file
            self.save_student_data()
            
            # Update student count display
            self.student_count.config(text=f"👥 Students: {len(self.known_face_names)}")
            
            # Success message
            messagebox.showinfo("Success", f"Student {name} (Roll: {roll}) enrolled successfully!")
            self.status_label.config(text=f"✅ New student enrolled: {name} ({roll})")
            
            dialog.destroy()
        
        tk.Button(button_frame, text="💾 Save Student", command=save_student,
                 font=("Arial", 12, "bold"), bg="green", fg="white", width=12).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="❌ Cancel", command=dialog.destroy,
                 font=("Arial", 12, "bold"), bg="red", fg="white", width=12).pack(side=tk.LEFT, padx=10)
        
        # Focus on name entry
        name_entry.focus()
    
    def show_students(self):
        """Show list of all enrolled students"""
        window = tk.Toplevel(self.root)
        window.title("👥 Enrolled Students")
        window.geometry("600x500")
        window.lift()
        window.configure(bg='white')
        
        main_frame = tk.Frame(window, bg='white', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="👥 All Enrolled Students", 
                font=("Arial", 18, "bold"), fg="navy", bg='white').pack(pady=(0, 20))
        
        if not self.known_face_names:
            tk.Label(main_frame, text="No students enrolled yet.\nStart the camera and use 'Add New Student' to enroll.", 
                    font=("Arial", 12), fg="gray", bg='white').pack(pady=50)
        else:
            # Create frame for listbox and scrollbar
            list_frame = tk.Frame(main_frame, bg='white')
            list_frame.pack(fill=tk.BOTH, expand=True)
            
            # Scrollbar
            scrollbar = tk.Scrollbar(list_frame)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # Listbox
            listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, 
                               font=("Arial", 11), height=15)
            
            # Add students to listbox
            for i, name in enumerate(self.known_face_names):
                listbox.insert(tk.END, f"{i+1:2d}. {name} (Roll: {self.known_face_rolls[i]})")
            
            listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.config(command=listbox.yview)
            
            # Summary
            tk.Label(main_frame, text=f"Total Students: {len(self.known_face_names)}", 
                    font=("Arial", 12, "bold"), fg="blue", bg='white').pack(pady=(20, 0))
    
    def show_attendance(self):
        """Show attendance records"""
        try:
            df = pd.read_csv(self.attendance_file)
            
            window = tk.Toplevel(self.root)
            window.title("📊 Attendance Records")
            window.geometry("800x600")
            window.lift()
            window.configure(bg='white')
            
            main_frame = tk.Frame(window, bg='white', padx=20, pady=20)
            main_frame.pack(fill=tk.BOTH, expand=True)
            
            tk.Label(main_frame, text="📊 Attendance Records", 
                    font=("Arial", 18, "bold"), fg="navy", bg='white').pack(pady=(0, 20))
            
            if df.empty:
                tk.Label(main_frame, text="No attendance records yet.\nStart the camera to begin tracking attendance.", 
                        font=("Arial", 12), fg="gray", bg='white').pack(pady=50)
            else:
                # Create treeview for better display
                tree_frame = tk.Frame(main_frame)
                tree_frame.pack(fill=tk.BOTH, expand=True)
                
                # Create treeview
                tree = ttk.Treeview(tree_frame, columns=('Name', 'Roll', 'Date', 'Time'), show='headings', height=15)
                tree.heading('Name', text='👤 Name')
                tree.heading('Roll', text='🎓 Roll')
                tree.heading('Date', text='📅 Date')
                tree.heading('Time', text='🕐 Time')
                
                # Configure column widths
                tree.column('Name', width=200)
                tree.column('Roll', width=100)
                tree.column('Date', width=150)
                tree.column('Time', width=150)
                
                # Add scrollbar
                tree_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
                tree.configure(yscrollcommand=tree_scrollbar.set)
                
                # Pack treeview and scrollbar
                tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
                tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
                
                # Add data to treeview
                for index, row in df.iterrows():
                    tree.insert('', 'end', values=(row['Name'], row['Roll'], row['Date'], row['Time']))
                
                # Summary
                today = datetime.now().strftime("%Y-%m-%d")
                today_records = df[df['Date'] == today]
                
                summary_frame = tk.Frame(main_frame, bg='white')
                summary_frame.pack(fill=tk.X, pady=(20, 0))
                
                tk.Label(summary_frame, text=f"Total Records: {len(df)}", 
                        font=("Arial", 12, "bold"), fg="blue", bg='white').pack(side=tk.LEFT)
                
                tk.Label(summary_frame, text=f"Today's Attendance: {len(today_records)}", 
                        font=("Arial", 12, "bold"), fg="green", bg='white').pack(side=tk.RIGHT)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error reading attendance records: {e}")
    
    def export_attendance(self):
        """Export attendance to timestamped CSV file"""
        try:
            # Read current attendance
            df = pd.read_csv(self.attendance_file)
            
            if df.empty:
                messagebox.showinfo("No Data", "No attendance records to export.")
                return
            
            # Create export filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            export_filename = f"attendance_export_{timestamp}.csv"
            
            # Export data
            df.to_csv(export_filename, index=False)
            
            # Success message
            messagebox.showinfo("Export Successful", 
                               f"Attendance records exported successfully!\n\nFile: {export_filename}\nRecords: {len(df)}")
            
            self.status_label.config(text=f"💾 Attendance exported to {export_filename}")
            
        except Exception as e:
            messagebox.showerror("Export Error", f"Error exporting attendance: {e}")
    
    def run(self):
        """Start the application"""
        def on_closing():
            if self.camera_running:
                self.stop_camera()
            self.root.destroy()
            print("👋 Attendance System closed successfully")
        
        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        
        # Show window and start
        self.root.deiconify()
        print("📺 GUI window is now visible - Ready to use!")
        self.root.mainloop()

# Main execution
if __name__ == "__main__":
    print("🚀 Starting Complete Attendance System...")
    print("🔧 All errors fixed and features implemented!")
    
    try:
        app = WorkingAttendanceSystem()
        app.run()
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        input("Press Enter to exit...")
