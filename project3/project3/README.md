# AI-Powered Attendance Monitoring System

A comprehensive facial recognition-based attendance system built with Python, OpenCV, and Tkinter.

## Features

✨ **Student Registration**
- Register new students with facial data capture
- Duplicate detection to prevent multiple registrations
- Captures 10 facial images for accurate recognition

📸 **Attendance Taking**
- Real-time facial recognition
- Subject-wise attendance tracking
- Date-based attendance records
- Automatic CSV export

📊 **Records Management**
- View registered students
- Browse attendance records by subject and date
- Excel-compatible CSV exports

## Project Structure

```
attendance_system/
│
├── main.py                          # Application entry point
├── requirements.txt                  # Dependencies
│
├── gui/                             # GUI modules
│   ├── __init__.py
│   ├── main_window.py               # Main menu
│   ├── registration_window.py       # Student registration
│   ├── attendance_window.py         # Attendance taking
│   └── records_window.py            # Records viewing
│
├── core/                            # Core functionality
│   ├── __init__.py
│   ├── face_recognition_engine.py   # Face recognition logic
│   └── database_manager.py          # Data management
│
└── data/                            # Data storage (auto-created)
    ├── students/                    # Student records
    │   └── students.csv
    ├── attendance/                  # Attendance records
    │   └── [Subject]_[Date].csv
    └── models/                      # ML models
        ├── face_model.yml
        └── labels.pkl
```

## Installation

### Prerequisites
- Python 3.8 or higher
- Webcam/Camera

### Steps

1. **Clone or download the project**

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Create necessary directories** (Optional - auto-created on first run)
```bash
mkdir -p data/students data/attendance data/models
mkdir -p gui core
```

4. **Create __init__.py files**
```bash
# In gui folder
touch gui/__init__.py

# In core folder
touch core/__init__.py
```

## Usage

### Running the Application

```bash
python main.py
```

### Step-by-Step Guide

#### 1. Register New Student

1. Click **"Register New Student"** button
2. Enter Student ID and Name
3. Click **"Start Camera"**
4. Position your face in the camera frame
5. Click **"Capture Face"** 10 times (with slight head movements)
6. Click **"Register Student"** to complete registration

**Note:** If you try to register a student with an existing ID, you'll receive an alert message.

#### 2. Take Attendance

1. Click **"Take Attendance"** button
2. Enter the Subject name
3. Click **"Start Attendance"**
4. Students appear in camera will be automatically recognized
5. Recognized students appear in the attendance list
6. Click **"Save Attendance"** to save records

**Note:** Attendance is saved as `[Subject]_[Date].csv` in the `data/attendance` folder.

#### 3. View Records

1. Click **"View Records"** button
2. **Student Records Tab:** View all registered students
3. **Attendance Records Tab:** Select and view attendance by subject/date
4. Click **"Refresh"** to update the lists

## Data Export

### Student Records
- Location: `data/students/students.csv`
- Format: Student ID, Name, Registration Date

### Attendance Records
- Location: `data/attendance/[Subject]_[Date].csv`
- Format: Student ID, Name, Time, Status, Date
- **Excel Compatible:** Open directly in Microsoft Excel or Google Sheets

## Features in Detail

### Duplicate Detection
The system prevents duplicate student registrations by:
- Checking Student ID before registration
- Displaying alert if ID already exists
- Maintaining data integrity

### Subject-wise Attendance
- Each subject has separate attendance records
- Files are named: `Math_2025-10-11.csv`, `Physics_2025-10-11.csv`, etc.
- Easy to track attendance by subject

### Face Recognition Accuracy
- Uses LBPH (Local Binary Patterns Histograms) algorithm
- 70% confidence threshold for recognition
- Captures multiple angles for better accuracy

## Troubleshooting

### Camera not working
- Ensure webcam is connected
- Check if other applications are using the camera
- Try changing camera index in code (0 to 1)

### Recognition accuracy low
- Ensure good lighting conditions
- Capture images from multiple angles during registration
- Ensure only one face is visible during capture

### CSV files not opening in Excel
- Files are saved in standard CSV format
- Open with: File → Open → Select CSV file
- Data will be properly formatted

## System Requirements

- **OS:** Windows 10/11, Linux, macOS
- **RAM:** Minimum 4GB
- **Camera:** Any USB/built-in webcam
- **Storage:** ~100MB for application + data

## Color Scheme

The application features a modern, user-friendly color scheme:
- **Primary:** Dark Navy (#1a1a2e)
- **Secondary:** Blue (#0f3460)
- **Accent 1:** Red (#e94560) - Registration
- **Accent 2:** Cyan (#00adb5) - Attendance
- **Accent 3:** Purple (#6c5ce7) - Records

## Security & Privacy

- All data stored locally
- No cloud uploads
- Face data used only for attendance
- CSV files can be password-protected separately

## Future Enhancements

- Email notifications
- Multi-camera support
- Attendance reports with statistics
- Export to PDF
- Admin authentication

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all dependencies are installed
3. Ensure camera permissions are granted

## License

This project is created for educational purposes.

---

**Developed with ❤️ using Python, OpenCV, and Tkinter**