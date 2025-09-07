#!/usr/bin/env python3
"""
Simple launcher for the Attendance System
"""

try:
    from attendance_system import AttendanceSystem
    
    print("Starting Automatic Attendance System...")
    print("Make sure your camera is connected and working.")
    print("\nInstructions:")
    print("- Green box: Known student (attendance will be marked automatically)")
    print("- Red box: Unknown person")
    print("- To add unknown person: Click 'Add New Student' button or press 'A' key")
    print("- Attendance is automatically updated with the latest time")
    print("\nStarting application...")
    
    app = AttendanceSystem()
    app.run()
    
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Please make sure all required packages are installed:")
    print("pip install opencv-python face-recognition numpy pandas pillow")
    
except Exception as e:
    print(f"Error starting application: {e}")
    print("Please check your camera connection and try again.")
