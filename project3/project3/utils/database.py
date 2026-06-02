"""
Database Management Module
"""

import csv
import os
from pathlib import Path
from datetime import datetime

class Database:
    def __init__(self):
        self.students_file = "data/students.csv"
        self.attendance_dir = "data/attendance"
        self.setup_database()
    
    def setup_database(self):
        """Initialize database files"""
        Path(self.attendance_dir).mkdir(parents=True, exist_ok=True)
        
        # Create students file if not exists
        if not os.path.exists(self.students_file):
            with open(self.students_file, 'w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["StudentID", "Name", "RegisteredDate"])
    
    def student_exists(self, student_id):
        """Check if student already exists"""
        if not os.path.exists(self.students_file):
            return False
        
        with open(self.students_file, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['StudentID'] == student_id:
                    return True
        return False
    
    def add_student(self, student_id, name):
        """Add new student to database"""
        if self.student_exists(student_id):
            raise ValueError("Student already exists")
        
        with open(self.students_file, 'a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([student_id, name, datetime.now().strftime("%Y-%m-%d")])
    
    def get_student_name(self, student_id):
        """Get student name by ID"""
        with open(self.students_file, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['StudentID'] == student_id:
                    return row['Name']
        return None
    
    def get_all_students(self):
        """Get all registered students"""
        students = []
        if os.path.exists(self.students_file):
            with open(self.students_file, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    students.append((row['StudentID'], row['Name']))
        return students
    
    def save_attendance(self, student_id, name, subject, date, time, status):
        """Save attendance record"""
        # Create subject-specific file
        filename = os.path.join(self.attendance_dir, f"{subject}_{date}.csv")
        
        file_exists = os.path.exists(filename)
        
        with open(filename, 'a', newline='') as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["StudentID", "Name", "Subject", "Date", "Time", "Status"])
            writer.writerow([student_id, name, subject, date, time, status])
    
    def get_attendance_records(self, subject="", date=""):
        """Get attendance records with optional filters"""
        records = []
        
        if not os.path.exists(self.attendance_dir):
            return records
        
        for filename in os.listdir(self.attendance_dir):
            if not filename.endswith('.csv'):
                continue
            
            # Apply filters
            if subject and not filename.startswith(subject):
                continue
            if date and not filename.endswith(f"{date}.csv"):
                continue
            
            filepath = os.path.join(self.attendance_dir, filename)
            with open(filepath, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    records.append((
                        row['StudentID'],
                        row['Name'],
                        row['Subject'],
                        row['Date'],
                        row['Time'],
                        row['Status']
                    ))
        
        return records