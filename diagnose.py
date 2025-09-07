#!/usr/bin/env python3
"""
Diagnostic script to identify attendance system issues
"""

import sys
import os

def check_imports():
    print("🔍 Checking required packages...")
    try:
        import cv2
        print("✅ OpenCV imported successfully")
        print(f"   Version: {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import tkinter as tk
        print("✅ Tkinter imported successfully")
    except ImportError as e:
        print(f"❌ Tkinter import failed: {e}")
        return False
    
    try:
        import face_recognition
        print("✅ Face recognition imported successfully")
    except ImportError as e:
        print(f"❌ Face recognition import failed: {e}")
        return False
    
    try:
        from PIL import Image, ImageTk
        print("✅ PIL imported successfully")
    except ImportError as e:
        print(f"❌ PIL import failed: {e}")
        return False
    
    return True

def check_camera():
    print("\n📹 Checking camera access...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Cannot access camera")
            print("Possible issues:")
            print("  - Camera is not connected")
            print("  - Camera is being used by another application")
            print("  - Camera permissions not granted")
            return False
        
        ret, frame = cap.read()
        if not ret:
            print("❌ Camera detected but cannot read frames")
            cap.release()
            return False
        
        print("✅ Camera access successful")
        print(f"   Frame size: {frame.shape[1]}x{frame.shape[0]}")
        cap.release()
        return True
        
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def check_gui():
    print("\n🖥️  Checking GUI capabilities...")
    try:
        import tkinter as tk
        
        # Test basic GUI creation
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Test if we can create widgets
        label = tk.Label(root, text="Test")
        button = tk.Button(root, text="Test")
        
        root.destroy()
        print("✅ GUI components work correctly")
        return True
        
    except Exception as e:
        print(f"❌ GUI test failed: {e}")
        return False

def check_permissions():
    print("\n🔐 Checking system information...")
    print(f"Operating System: {sys.platform}")
    
    if sys.platform == "darwin":  # macOS
        print("📋 macOS detected - Camera permissions info:")
        print("   To grant camera permissions:")
        print("   1. Open System Preferences")
        print("   2. Go to Security & Privacy")
        print("   3. Click on Camera")
        print("   4. Make sure Terminal or Python is checked")
        print("   5. You may need to restart Terminal after granting permissions")

def main():
    print("=" * 60)
    print("🔧 ATTENDANCE SYSTEM DIAGNOSTIC")
    print("=" * 60)
    
    all_good = True
    
    if not check_imports():
        all_good = False
    
    if not check_camera():
        all_good = False
    
    if not check_gui():
        all_good = False
    
    check_permissions()
    
    print("\n" + "=" * 60)
    if all_good:
        print("🎉 ALL CHECKS PASSED!")
        print("The attendance system should work properly.")
        print("If you're still having issues, try:")
        print("1. Restarting Terminal")
        print("2. Checking camera permissions in System Preferences")
        print("3. Closing other applications that might use the camera")
    else:
        print("❌ SOME ISSUES DETECTED")
        print("Please fix the issues above before running the attendance system.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
