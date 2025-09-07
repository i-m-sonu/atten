# 🎓 Smart Attendance System

An intelligent face recognition-based attendance system built with Python, Flask, and OpenCV. This system automatically tracks student attendance using real-time facial recognition technology with a modern web interface.

## ✨ Features

- **🔍 Real-time Face Recognition**: Automatic detection and recognition of enrolled students
- **📷 Camera Integration**: Live video feed with face detection overlay
- **👥 Student Management**: Easy enrollment and deletion of students with roll numbers
- **📊 Attendance Tracking**: Automatic attendance marking with timestamps
- **🌐 Web Interface**: Modern, responsive web UI for easy interaction
- **📈 Dashboard**: Real-time statistics and attendance reports
- **🗑️ Student Deletion**: Remove enrolled students with confirmation dialogs
- **📋 Export Reports**: View and export attendance data in CSV format

## 🚀 Quick Start

### Prerequisites

- Python 3.7+
- Webcam/Camera
- macOS/Linux/Windows

### Installation

1. **Clone or download the project**
   ```bash
   cd /path/to/your/project
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install flask opencv-python face_recognition numpy pandas
   ```

4. **Run the application**
   ```bash
   python web_robust_attendance.py
   ```

5. **Access the web interface**
   Open your browser and go to: `http://127.0.0.1:8080`

## 📖 Usage Guide

### 🎯 Getting Started

1. **Start the System**: Run the Python script and open the web interface
2. **Start Camera**: Click the "Start Camera" button to begin video feed
3. **Enroll Students**: Click "Add Student" to register new students
4. **Track Attendance**: Students will be automatically recognized and marked present

### 👨‍🎓 Student Enrollment

1. Click **"Add Student"** button
2. Position your face in the camera view
3. Enter **Student Name** (required)
4. Enter **Roll Number** (optional)
5. Click **"Enroll Student"**
6. Student is now registered in the system

### 📊 Viewing Attendance

1. Click **"View Report"** to see attendance records
2. Data includes: Name, Roll Number, Date, and Time
3. Reports show all attendance entries with timestamps
4. Data is automatically saved in CSV format

### 🗑️ Managing Students

- **View Enrolled Students**: See all registered students in the sidebar
- **Delete Students**: Click the red "🗑️ Delete" button next to any student
- **Confirmation Required**: System asks for confirmation before deletion

## 📁 Project Structure

```
attendance-system/
├── web_robust_attendance.py    # Main Flask application
├── templates/
│   └── attendance.html         # Web interface template
├── students.json              # Student data and face encodings
├── attendance.csv             # Attendance records
├── .venv/                     # Virtual environment
└── README.md                  # This file
```

## 🔧 System Architecture

### Backend Components

- **Flask Web Server**: Handles HTTP requests and serves the web interface
- **Face Recognition Engine**: Uses face_recognition library for detection and encoding
- **OpenCV Camera Handler**: Manages camera input and video processing
- **Data Persistence**: JSON for student data, CSV for attendance records

### Frontend Components

- **Modern Web UI**: Responsive HTML/CSS/JavaScript interface
- **Real-time Video**: MJPEG streaming for live camera feed
- **Interactive Dashboard**: Statistics and controls
- **Modal Dialogs**: For student enrollment and reports

## 📊 Data Storage

### Student Data (`students.json`)
```json
[
  {
    "name": "John Doe",
    "roll": "CS101",
    "encoding": [face_encoding_array]
  }
]
```

### Attendance Records (`attendance.csv`)
```csv
Name,Roll,Date,Time
John Doe,CS101,2025-09-07,14:30:15
Jane Smith,CS102,2025-09-07,14:31:22
```

## ⚡ API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main web interface |
| POST | `/api/camera/start` | Start camera feed |
| POST | `/api/camera/stop` | Stop camera feed |
| GET | `/api/camera/status` | Get camera status |
| GET | `/api/video/feed` | MJPEG video stream |
| GET | `/api/students` | Get enrolled students |
| POST | `/api/students` | Enroll new student |
| DELETE | `/api/students/<name>` | Delete student |
| GET | `/api/attendance` | Get attendance records |
| GET | `/api/stats` | Get system statistics |

## 🛠️ Configuration

### Camera Settings
- **Resolution**: 640x480 (configurable)
- **Frame Rate**: ~10 FPS for optimal performance
- **Face Detection**: Optimized for real-time processing

### Recognition Settings
- **Tolerance**: 0.6 (adjustable for accuracy vs speed)
- **Upsample**: 1x (balance between accuracy and performance)
- **Throttling**: 10-second cooldown between attendance marks

## 🎨 User Interface

### Main Dashboard
- **Live Camera Feed**: Real-time video with face detection boxes
- **Control Panel**: Start/stop camera, add students, view reports
- **Statistics**: Total students, attendance records, today's count
- **Student List**: Enrolled students with delete options

### Visual Indicators
- **Green Boxes**: Known/enrolled students
- **Red Boxes**: Unknown faces
- **Status Messages**: Success/error feedback
- **Real-time Updates**: Automatic refresh of data

## 🔒 Security Features

- **Face Encoding**: Secure storage of facial features (not images)
- **Confirmation Dialogs**: Prevent accidental deletions
- **Data Validation**: Input sanitization and error handling
- **Local Storage**: All data stored locally, no external dependencies

## 🐛 Troubleshooting

### Common Issues

1. **Camera Not Found**
   - Check camera permissions
   - Ensure no other applications are using the camera
   - Try restarting the application

2. **Face Not Recognized**
   - Ensure good lighting conditions
   - Position face clearly in camera view
   - Check if student is properly enrolled

3. **Installation Issues**
   - Ensure all dependencies are installed
   - Check Python version compatibility
   - Try using virtual environment

### Error Messages

- `"Cannot access camera"`: Camera permission or hardware issue
- `"No face detected"`: Position face in camera view during enrollment
- `"Student already enrolled"`: Name already exists in database

## 📈 Performance Tips

- **Lighting**: Use good lighting for better face recognition
- **Distance**: Maintain 2-3 feet distance from camera
- **Multiple Angles**: Enroll with slight head movements for better accuracy
- **Regular Updates**: Keep student list current by removing inactive students

## 🔄 Updates and Maintenance

### Regular Tasks
- **Backup Data**: Regularly backup `students.json` and `attendance.csv`
- **Clean Logs**: Monitor and clean attendance records as needed
- **Update Dependencies**: Keep libraries updated for security

### Data Management
- **Export Data**: Copy CSV files for external analysis
- **Archive Records**: Move old attendance data to archive folders
- **Database Cleanup**: Remove inactive students periodically

## 🤝 Contributing

This is a complete attendance management system. To modify or extend:

1. **Fork the project**
2. **Create feature branch**: `git checkout -b feature-name`
3. **Test thoroughly**: Ensure all features work correctly
4. **Document changes**: Update README if needed

## 📄 License

This project is for educational and internal use. Ensure compliance with privacy regulations when using facial recognition technology.

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all dependencies are installed correctly
3. Ensure camera permissions are granted
4. Check system requirements are met

---

**Built with ❤️ using Python, Flask, OpenCV, and face_recognition**

*Last updated: September 7, 2025*
