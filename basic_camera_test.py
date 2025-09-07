#!/usr/bin/env python3
"""
Ultra Basic Camera Test - Just shows raw camera feed
"""

import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import cv2
import tkinter as tk
from PIL import Image, ImageTk

class BasicCameraTest:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🔵 BASIC CAMERA TEST")
        self.root.geometry("800x600")
        
        # Force window to front
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after(100, lambda: self.root.attributes('-topmost', False))
        
        self.cap = None
        self.running = False
        
        # Create GUI
        self.setup_gui()
        
        # Auto start camera
        self.root.after(500, self.start_camera)
        
        print("🔵 BASIC CAMERA TEST STARTED")
    
    def setup_gui(self):
        # Title
        tk.Label(self.root, text="🔵 BASIC CAMERA TEST", 
                font=("Arial", 24, "bold"), fg="blue").pack(pady=20)
        
        # Camera display area
        self.camera_frame = tk.Frame(self.root, bg="black", relief="solid", bd=2)
        self.camera_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        self.video_label = tk.Label(self.camera_frame, 
                                   text="📷 CAMERA STARTING...\n\nPlease wait...", 
                                   font=("Arial", 18, "bold"), 
                                   fg="yellow", bg="black")
        self.video_label.pack(expand=True)
        
        # Simple controls
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="🟢 START", command=self.start_camera,
                 font=("Arial", 16, "bold"), bg="green", fg="white", width=10).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="🔴 STOP", command=self.stop_camera,
                 font=("Arial", 16, "bold"), bg="red", fg="white", width=10).pack(side=tk.LEFT, padx=10)
        
        # Status
        self.status = tk.Label(self.root, text="Initializing...", 
                              font=("Arial", 14), fg="blue")
        self.status.pack(pady=10)
    
    def start_camera(self):
        if self.running:
            return
        
        try:
            print("🔄 Starting camera...")
            self.status.config(text="🔄 Starting camera...")
            
            # Try to open camera
            self.cap = cv2.VideoCapture(0)
            
            # Wait for camera to initialize
            import time
            time.sleep(1)
            
            if not self.cap.isOpened():
                raise Exception("Camera not accessible")
            
            # Test frame
            ret, frame = self.cap.read()
            if not ret:
                raise Exception("Cannot read from camera")
            
            print("✅ Camera opened successfully!")
            self.status.config(text="✅ Camera running - Video should appear above")
            
            self.running = True
            self.update_frame()
            
        except Exception as e:
            error_msg = f"❌ Error: {e}"
            print(error_msg)
            self.status.config(text=error_msg)
            self.video_label.config(text=f"❌ CAMERA ERROR\n\n{e}")
    
    def stop_camera(self):
        print("🔴 Stopping camera...")
        self.running = False
        
        if self.cap:
            self.cap.release()
        
        self.video_label.config(image="", text="📷 CAMERA STOPPED\n\nClick START to resume")
        self.status.config(text="🔴 Camera stopped")
    
    def update_frame(self):
        if not self.running or not self.cap:
            return
        
        try:
            ret, frame = self.cap.read()
            if not ret:
                print("⚠️ Failed to read frame")
                return
            
            # Flip for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Add some text to confirm it's working
            cv2.putText(frame, "LIVE CAMERA FEED", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            cv2.putText(frame, f"Frame: {cv2.getTickCount()}", (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            # Convert to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convert to PIL Image
            pil_image = Image.fromarray(frame_rgb)
            
            # Resize to fit display
            pil_image = pil_image.resize((640, 480), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(pil_image)
            
            # Update label
            self.video_label.configure(image=photo, text="")
            self.video_label.image = photo  # Keep reference
            
            print(".", end="", flush=True)  # Progress indicator
            
        except Exception as e:
            print(f"\n⚠️ Frame error: {e}")
        
        # Schedule next update
        if self.running:
            self.root.after(33, self.update_frame)  # ~30 FPS
    
    def run(self):
        def on_close():
            self.stop_camera()
            self.root.destroy()
            print("\n👋 Camera test closed")
        
        self.root.protocol("WM_DELETE_WINDOW", on_close)
        
        print("📺 GUI window should be visible now!")
        self.root.mainloop()

if __name__ == "__main__":
    print("🚀 Starting BASIC CAMERA TEST...")
    app = BasicCameraTest()
    app.run()
