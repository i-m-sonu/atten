#!/usr/bin/env python3
"""
Camera test script to verify camera functionality
"""

import cv2
import sys

def test_camera():
    print("Testing camera access...")
    
    # Try to access camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Cannot access camera")
        print("Please check:")
        print("- Camera is connected")
        print("- Camera is not being used by another application")
        print("- Camera permissions are granted")
        return False
    
    print("✅ Camera access successful!")
    
    # Test reading a frame
    ret, frame = cap.read()
    if ret:
        print("✅ Camera frame capture successful!")
        print(f"Frame dimensions: {frame.shape[1]}x{frame.shape[0]}")
    else:
        print("❌ Error: Cannot read frame from camera")
        cap.release()
        return False
    
    cap.release()
    print("✅ Camera test completed successfully!")
    return True

if __name__ == "__main__":
    if test_camera():
        print("\n🚀 Your camera is ready for the attendance system!")
        print("You can now run: python attendance_system.py")
    else:
        print("\n❌ Camera test failed. Please fix camera issues before running the attendance system.")
        sys.exit(1)
