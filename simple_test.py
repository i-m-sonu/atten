#!/usr/bin/env python3
"""
Simple test version of the attendance system
"""

import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import cv2
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import sys

class SimpleAttendanceTest:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Attendance System - Test")
        self.root.geometry("800x600")
        
        self.cap = None
        self.camera_running = False
        
        self.setup_gui()
    
    def setup_gui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Camera Test - Attendance System", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Camera display
        self.camera_label = ttk.Label(main_frame, text="Camera feed will appear here")
        self.camera_label.pack(pady=20)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Start Camera", 
                  command=self.start_camera).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Stop Camera", 
                  command=self.stop_camera).pack(side=tk.LEFT, padx=5)
        
        # Status
        self.status_label = ttk.Label(main_frame, text="Ready to test camera...")
        self.status_label.pack(pady=10)
    
    def start_camera(self):
        try:
            print("Attempting to start camera...")
            self.cap = cv2.VideoCapture(0)
            
            if not self.cap.isOpened():
                self.status_label.config(text="❌ Cannot access camera")
                messagebox.showerror("Camera Error", "Cannot access camera. Please check camera permissions.")
                return
            
            # Test reading a frame
            ret, frame = self.cap.read()
            if not ret:
                self.status_label.config(text="❌ Cannot read camera frames")
                messagebox.showerror("Camera Error", "Camera detected but cannot read frames.")
                self.cap.release()
                return
            
            self.camera_running = True
            self.status_label.config(text="✅ Camera started successfully")
            self.update_camera()
            
        except Exception as e:
            self.status_label.config(text=f"❌ Error: {str(e)}")
            messagebox.showerror("Error", f"Camera error: {str(e)}")
    
    def stop_camera(self):
        self.camera_running = False
        if self.cap:
            self.cap.release()
        self.status_label.config(text="Camera stopped")
        self.camera_label.config(image="", text="Camera feed will appear here")
    
    def update_camera(self):
        if self.camera_running and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                # Flip frame and resize
                frame = cv2.flip(frame, 1)
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_pil = Image.fromarray(frame_rgb)
                frame_pil = frame_pil.resize((640, 480), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(frame_pil)
                
                self.camera_label.configure(image=photo, text="")
                self.camera_label.image = photo
            
            # Schedule next update
            self.root.after(30, self.update_camera)
    
    def run(self):
        def on_closing():
            self.stop_camera()
            self.root.destroy()
        
        self.root.protocol("WM_DELETE_WINDOW", on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleAttendanceTest()
    app.run()
