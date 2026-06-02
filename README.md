# Face-Recognition-Attendance-System
Face Recognition Attendance System built using Python, OpenCV, Tkinter and CSV for automated attendance management.
## Overview

AI-Powered Attendance Monitoring System is a Python-based desktop application that automates attendance tracking using Face Recognition technology. The system identifies registered users through a webcam and marks attendance automatically, reducing manual effort and preventing proxy attendance.

## Features

* Face Recognition-Based Attendance
* Automatic Attendance Marking
* Student Registration and Face Dataset Creation
* Attendance Record Management
* User-Friendly GUI using Tkinter
* Responsive Desktop Interface
* Database Integration
* Automatic Folder and Data Management

## Technologies Used

* Python
* Tkinter
* OpenCV
* Pillow (PIL)
* SQLite Database
* Face Recognition Algorithms

## Project Structure

```text
AI-Attendance-System/
│
├── gui/
│   └── main_window.py
│
├── utils/
│   ├── database.py
│   └── face_recognition.py
│
├── data/
│   ├── faces/
│   ├── attendance/
│   └── models/
│
└── main.py
```

## How It Works

1. Register a student's face in the system.
2. Face images are stored in the dataset folder.
3. The system trains the face recognition model.
4. During attendance, the webcam captures live video.
5. The face recognition module identifies the student.
6. Attendance is automatically marked and stored in the database.

## Advantages

* Eliminates manual attendance process.
* Reduces proxy attendance.
* Saves time and effort.
* Maintains digital attendance records.
* Easy to use graphical interface.
* Can be used in schools, colleges, and offices.

## Limitations

* Accuracy depends on lighting conditions.
* Face masks may affect recognition.
* Requires a working camera.
* Large datasets may increase processing time.
* Face data must be stored securely for privacy.

## Challenges Faced

### 1. Face Recognition Accuracy

Different lighting conditions and camera angles affected recognition performance.

### 2. Real-Time Processing

Handling live camera feed while maintaining smooth GUI performance.

### 3. Dataset Management

Managing multiple face samples and training data efficiently.

### 4. Duplicate Attendance Entries

Preventing the same user from being marked present multiple times.

## Solutions Implemented

* Collected multiple face samples per user.
* Optimized image processing workflow.
* Added attendance validation logic.
* Structured the project into separate modules for maintainability.

## Future Enhancements

* Cloud Database Integration
* Mobile Application Support
* Real-Time CCTV Integration
* Email Attendance Reports
* Mask Detection Feature
* Multi-Face Attendance Tracking

## Installation

```bash
git clone <repository-url>
cd AI-Attendance-System
pip install -r requirements.txt
python main.py
```

## Author

Palak Pant

BCA Student | Frontend & Python Developer

## License

This project is developed for educational and learning purposes.
