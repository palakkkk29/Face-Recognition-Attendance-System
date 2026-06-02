"""
AI-Powered Attendance Monitoring System
Main Application Entry Point
"""

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
from pathlib import Path

# Import custom modules
from gui.main_window import MainWindow
from utils.database import Database
from utils.face_recognition import FaceRecognitionSystem

class AttendanceApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("AI Attendance System")
        self.root.configure(bg="#1a1a2e")
        self.root.resizable(True, True)

        # Responsive sizing: 85 % of screen, capped at 1100×700
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        w = min(int(sw * 0.85), 1100)
        h = min(int(sh * 0.85), 700)
        self.root.geometry(f"{w}x{h}")
        self.root.minsize(800, 560)
        
        # Initialize database and face recognition system
        self.setup_directories()
        self.db = Database()
        self.face_system = FaceRecognitionSystem()
        
        # Create main window
        self.main_window = MainWindow(self.root, self.db, self.face_system)
        
        # Center window
        self.center_window()
        
    def setup_directories(self):
        """Create necessary directories"""
        directories = ['data/faces', 'data/attendance', 'data/models']
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AttendanceApp()
    app.run()