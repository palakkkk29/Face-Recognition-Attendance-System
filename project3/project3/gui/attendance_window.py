"""
Industrial-Level Attendance Taking Window
"""

import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk, ImageDraw, ImageFilter
from datetime import datetime
import math

class AttendanceWindow:
    def __init__(self, parent, database, face_system):
        self.window = tk.Toplevel(parent)
        self.window.title("AI Attendance System")
        self.window.configure(bg="#0a0e27")

        # Responsive sizing: 92% of screen, capped at 1200×820
        sw = self.window.winfo_screenwidth()
        sh = self.window.winfo_screenheight()
        w = min(int(sw * 0.92), 1200)
        h = min(int(sh * 0.92), 820)
        self.window.geometry(f"{w}x{h}")
        self.window.minsize(700, 500)
        self.window.resizable(True, True)
        
        self.db = database
        self.face_system = face_system
        self.cap = None
        self.is_capturing = False
        self.marked_students = set()
        self.animation_frame = 0
        
        # Modern color palette
        self.colors = {
            'bg_primary': '#0a0e27',
            'bg_secondary': '#151a35',
            'card_bg': '#1a1f3a',
            'card_hover': '#1f2541',
            'accent_blue': '#3b82f6',
            'accent_purple': '#8b5cf6',
            'success': '#10b981',
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'text_primary': '#ffffff',
            'text_secondary': '#94a3b8',
            'border': '#2d3548'
        }
        
        self.setup_styles()
        self.create_widgets()
        self.animate_entrance()
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def setup_styles(self):
        """Setup ttk styles for modern look"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Entry style
        style.configure(
            'Modern.TEntry',
            fieldbackground=self.colors['card_bg'],
            background=self.colors['card_bg'],
            foreground=self.colors['text_primary'],
            bordercolor=self.colors['border'],
            lightcolor=self.colors['accent_blue'],
            darkcolor=self.colors['accent_blue'],
            borderwidth=2,
            relief=tk.FLAT
        )
    
    def create_widgets(self):
        """Create modern industrial-level widgets with scrollable fallback"""
        # Outer wrapper
        outer = tk.Frame(self.window, bg=self.colors['bg_primary'])
        outer.pack(fill=tk.BOTH, expand=True)

        # Control bar is OUTSIDE the scroll area so it's always visible
        self.create_control_bar(outer)

        # Scrollable area for the rest of the content
        self._canvas = tk.Canvas(outer, bg=self.colors['bg_primary'], highlightthickness=0)
        v_scroll = tk.Scrollbar(outer, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=v_scroll.set)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self._inner = tk.Frame(self._canvas, bg=self.colors['bg_primary'])
        self._canvas_win = self._canvas.create_window((0, 0), window=self._inner, anchor="nw")

        self._inner.bind(
            "<Configure>",
            lambda e: self._canvas.configure(scrollregion=self._canvas.bbox("all"))
        )
        self._canvas.bind(
            "<Configure>",
            lambda e: self._canvas.itemconfig(self._canvas_win, width=e.width)
        )
        # Mouse-wheel scrolling (cleaned up on window close)
        self._mw_id = self._canvas.bind_all(
            "<MouseWheel>",
            lambda e: self._canvas.yview_scroll(int(-1*(e.delta/120)), "units")
        )

        main_container = tk.Frame(self._inner, bg=self.colors['bg_primary'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # Header
        self.create_header(main_container)

        # Content area
        content_frame = tk.Frame(main_container, bg=self.colors['bg_primary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)

        # Left panel - Form + Camera
        left_panel = tk.Frame(content_frame, bg=self.colors['bg_primary'])
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        self.create_form_section(left_panel)
        self.create_camera_section(left_panel)

        # Right panel - Stats + list
        right_panel = tk.Frame(content_frame, bg=self.colors['bg_primary'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(12, 0))
        right_panel.config(width=320)
        self.create_stats_section(right_panel)
        self.create_attendance_list(right_panel)
    
    def create_header(self, parent):
        """Create modern header with gradient effect"""
        header = tk.Frame(parent, bg=self.colors['bg_secondary'], height=70)
        header.pack(fill=tk.X, pady=(0, 10))
        header.pack_propagate(False)

        title_frame = tk.Frame(header, bg=self.colors['bg_secondary'])
        title_frame.pack(expand=True)

        icon_label = tk.Label(
            title_frame,
            text="👤",
            font=("Segoe UI Emoji", 22),
            bg=self.colors['bg_secondary'],
            fg=self.colors['accent_blue']
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 10))

        title_container = tk.Frame(title_frame, bg=self.colors['bg_secondary'])
        title_container.pack(side=tk.LEFT)

        title = tk.Label(
            title_container,
            text="AI Attendance System",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_primary']
        )
        title.pack(anchor=tk.W)

        subtitle = tk.Label(
            title_container,
            text="Facial Recognition Technology",
            font=("Segoe UI", 9),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_secondary']
        )
        subtitle.pack(anchor=tk.W)

        live_frame = tk.Frame(title_frame, bg=self.colors['bg_secondary'])
        live_frame.pack(side=tk.LEFT, padx=(20, 0))

        self.status_indicator = tk.Canvas(
            live_frame,
            width=12,
            height=12,
            bg=self.colors['bg_secondary'],
            highlightthickness=0
        )
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 6))
        self.status_indicator.create_oval(2, 2, 10, 10, fill=self.colors['text_secondary'], outline="")

        self.status_label = tk.Label(
            live_frame,
            text="Ready",
            font=("Segoe UI", 9),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_secondary']
        )
        self.status_label.pack(side=tk.LEFT)
    
    def create_form_section(self, parent):
        """Create modern form section"""
        form_card = self.create_card(parent, "Session Details")
        form_card.pack(fill=tk.X, pady=(0, 20))
        
        form_content = tk.Frame(form_card, bg=self.colors['card_bg'])
        form_content.pack(fill=tk.X, padx=25, pady=(0, 20))
        
        # Subject input with modern styling
        subject_frame = tk.Frame(form_content, bg=self.colors['card_bg'])
        subject_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(
            subject_frame,
            text="Subject / Course",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary']
        ).pack(anchor=tk.W, pady=(0, 8))
        
        entry_wrapper = tk.Frame(subject_frame, bg=self.colors['border'], bd=0)
        entry_wrapper.pack(fill=tk.X)
        
        self.subject_entry = tk.Entry(
            entry_wrapper,
            font=("Segoe UI", 13),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_primary'],
            insertbackground=self.colors['accent_blue'],
            relief=tk.FLAT,
            bd=0
        )
        self.subject_entry.pack(fill=tk.X, padx=2, pady=2, ipady=10, ipadx=15)
        self.subject_entry.insert(0, "Enter subject name...")
        self.subject_entry.bind('<FocusIn>', lambda e: self.on_entry_focus(e, True))
        self.subject_entry.bind('<FocusOut>', lambda e: self.on_entry_focus(e, False))
        
        # Date and time display
        datetime_frame = tk.Frame(form_content, bg=self.colors['card_bg'])
        datetime_frame.pack(fill=tk.X)
        
        # Date
        date_col = tk.Frame(datetime_frame, bg=self.colors['card_bg'])
        date_col.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        tk.Label(
            date_col,
            text="📅 Date",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary']
        ).pack(anchor=tk.W, pady=(0, 8))
        
        date_display = tk.Frame(date_col, bg=self.colors['bg_secondary'], bd=0)
        date_display.pack(fill=tk.X)
        
        self.date_label = tk.Label(
            date_display,
            text=datetime.now().strftime("%B %d, %Y"),
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['accent_blue'],
            anchor=tk.W
        )
        self.date_label.pack(fill=tk.X, padx=15, pady=10)
        
        # Time
        time_col = tk.Frame(datetime_frame, bg=self.colors['card_bg'])
        time_col.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Label(
            time_col,
            text="🕐 Time",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary']
        ).pack(anchor=tk.W, pady=(0, 8))
        
        time_display = tk.Frame(time_col, bg=self.colors['bg_secondary'], bd=0)
        time_display.pack(fill=tk.X)
        
        self.time_label = tk.Label(
            time_display,
            text=datetime.now().strftime("%I:%M %p"),
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['success'],
            anchor=tk.W
        )
        self.time_label.pack(fill=tk.X, padx=15, pady=10)
        
        self.update_time()
    
    def create_camera_section(self, parent):
        """Create modern camera section"""
        camera_card = self.create_card(parent, "Live Camera Feed")
        camera_card.pack(fill=tk.BOTH, expand=True)
        
        camera_content = tk.Frame(camera_card, bg=self.colors['card_bg'])
        camera_content.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 12))

        # Camera wrapper – no fixed height so it flexes with window
        camera_wrapper = tk.Frame(
            camera_content,
            bg=self.colors['bg_secondary'],
            bd=0
        )
        camera_wrapper.pack(fill=tk.BOTH, expand=True)

        self.camera_label = tk.Label(
            camera_wrapper,
            bg=self.colors['bg_secondary'],
            text="📷\n\nCamera feed will appear here\n\nClick 'Start Recognition' to begin",
            font=("Segoe UI", 11),
            fg=self.colors['text_secondary']
        )
        self.camera_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER, relwidth=1, relheight=1)
    
    def create_stats_section(self, parent):
        """Create statistics cards"""
        stats_container = tk.Frame(parent, bg=self.colors['bg_primary'])
        stats_container.pack(fill=tk.X, pady=(0, 20))
        
        # Present count card
        present_card = tk.Frame(
            stats_container,
            bg=self.colors['card_bg'],
            bd=0
        )
        present_card.pack(fill=tk.X, pady=(0, 15))
        
        present_inner = tk.Frame(present_card, bg=self.colors['card_bg'])
        present_inner.pack(fill=tk.X, padx=25, pady=20)
        
        tk.Label(
            present_inner,
            text="Students Present",
            font=("Segoe UI", 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary']
        ).pack(anchor=tk.W)
        
        self.present_count = tk.Label(
            present_inner,
            text="0",
            font=("Segoe UI", 36, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['success']
        )
        self.present_count.pack(anchor=tk.W, pady=(5, 0))
        
        # Progress indicator
        progress_frame = tk.Frame(present_inner, bg=self.colors['card_bg'])
        progress_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.progress_bar = tk.Canvas(
            progress_frame,
            height=6,
            bg=self.colors['bg_secondary'],
            highlightthickness=0
        )
        self.progress_bar.pack(fill=tk.X)
        
        # Recognition accuracy card
        accuracy_card = tk.Frame(
            stats_container,
            bg=self.colors['card_bg'],
            bd=0
        )
        accuracy_card.pack(fill=tk.X)
        
        accuracy_inner = tk.Frame(accuracy_card, bg=self.colors['card_bg'])
        accuracy_inner.pack(fill=tk.X, padx=25, pady=20)
        
        tk.Label(
            accuracy_inner,
            text="Recognition Status",
            font=("Segoe UI", 11),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary']
        ).pack(anchor=tk.W)
        
        self.accuracy_label = tk.Label(
            accuracy_inner,
            text="Standby",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['accent_blue']
        )
        self.accuracy_label.pack(anchor=tk.W, pady=(5, 0))
    
    def create_attendance_list(self, parent):
        """Create modern attendance list"""
        list_card = self.create_card(parent, "Attendance Log")
        list_card.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        list_content = tk.Frame(list_card, bg=self.colors['card_bg'])
        list_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Custom scrollable frame
        canvas = tk.Canvas(
            list_content,
            bg=self.colors['bg_secondary'],
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(list_content, orient=tk.VERTICAL, command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_secondary'])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Empty state
        self.empty_state = tk.Label(
            self.scrollable_frame,
            text="👥\n\nNo students marked yet\n\nStart recognition to begin",
            font=("Segoe UI", 11),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_secondary'],
            justify=tk.CENTER
        )
        self.empty_state.pack(expand=True, pady=50)
    
    def create_control_bar(self, parent):
        """Create modern control bar – always visible at the bottom"""
        # Separator line
        separator = tk.Frame(parent, bg=self.colors['border'], height=1)
        separator.pack(fill=tk.X, side=tk.BOTTOM)

        control_bar = tk.Frame(parent, bg=self.colors['bg_secondary'])
        control_bar.pack(fill=tk.X, side=tk.BOTTOM, pady=0)

        button_inner = tk.Frame(control_bar, bg=self.colors['bg_secondary'])
        button_inner.pack(pady=10)

        # Start/Stop button
        self.start_btn = tk.Button(
            button_inner,
            text="🚀 Start Recognition",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['accent_blue'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            bd=0,
            padx=22,
            pady=10,
            command=self.toggle_camera,
            cursor="hand2",
            activebackground=self.colors['accent_purple'],
            activeforeground=self.colors['text_primary']
        )
        self.start_btn.grid(row=0, column=0, padx=6)
        self.add_button_hover(self.start_btn, self.colors['accent_blue'], self.colors['accent_purple'])

        # Save button
        self.save_btn = tk.Button(
            button_inner,
            text="💾 Save Attendance",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['success'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            bd=0,
            padx=22,
            pady=10,
            command=self.save_attendance,
            cursor="hand2",
            state=tk.DISABLED,
            activebackground='#059669',
            activeforeground=self.colors['text_primary']
        )
        self.save_btn.grid(row=0, column=1, padx=6)

        # Cancel button
        cancel_btn = tk.Button(
            button_inner,
            text="✖ Cancel",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary'],
            relief=tk.FLAT,
            bd=0,
            padx=22,
            pady=10,
            command=self.on_close,
            cursor="hand2",
            activebackground=self.colors['danger'],
            activeforeground=self.colors['text_primary']
        )
        cancel_btn.grid(row=0, column=2, padx=6)
        self.add_button_hover(cancel_btn, self.colors['card_bg'], self.colors['danger'])
    
    def create_card(self, parent, title):
        """Create a modern card container"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], bd=0)
        
        # Card header
        header = tk.Frame(card, bg=self.colors['card_bg'])
        header.pack(fill=tk.X, padx=25, pady=(20, 15))
        
        tk.Label(
            header,
            text=title,
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary']
        ).pack(side=tk.LEFT)
        
        # Decorative line
        line = tk.Frame(card, bg=self.colors['border'], height=1)
        line.pack(fill=tk.X, padx=25)
        
        return card
    
    def add_button_hover(self, button, normal_color, hover_color):
        """Add hover effect to buttons"""
        button.bind('<Enter>', lambda e: button.config(bg=hover_color))
        button.bind('<Leave>', lambda e: button.config(bg=normal_color))
    
    def on_entry_focus(self, event, focused):
        """Handle entry focus events"""
        entry = event.widget
        if focused and entry.get() == "Enter subject name...":
            entry.delete(0, tk.END)
            entry.config(fg=self.colors['text_primary'])
        elif not focused and entry.get() == "":
            entry.insert(0, "Enter subject name...")
            entry.config(fg=self.colors['text_secondary'])
    
    def add_student_to_list(self, student_id, student_name):
        """Add student to attendance list with animation"""
        if hasattr(self, 'empty_state'):
            self.empty_state.destroy()
        
        student_frame = tk.Frame(
            self.scrollable_frame,
            bg=self.colors['card_bg'],
            bd=0
        )
        student_frame.pack(fill=tk.X, padx=5, pady=3)
        
        content = tk.Frame(student_frame, bg=self.colors['card_bg'])
        content.pack(fill=tk.X, padx=15, pady=12)
        
        # Checkmark
        tk.Label(
            content,
            text="✓",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['success']
        ).pack(side=tk.LEFT, padx=(0, 12))
        
        # Student info
        info_frame = tk.Frame(content, bg=self.colors['card_bg'])
        info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        tk.Label(
            info_frame,
            text=student_name,
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            anchor=tk.W
        ).pack(fill=tk.X)
        
        tk.Label(
            info_frame,
            text=f"ID: {student_id}",
            font=("Segoe UI", 9),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary'],
            anchor=tk.W
        ).pack(fill=tk.X)
        
        # Timestamp
        tk.Label(
            content,
            text=datetime.now().strftime("%I:%M %p"),
            font=("Segoe UI", 9),
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary']
        ).pack(side=tk.RIGHT)
    
    def update_time(self):
        """Update time display"""
        if hasattr(self, 'time_label'):
            self.time_label.config(text=datetime.now().strftime("%I:%M %p"))
            self.window.after(1000, self.update_time)
    
    def animate_entrance(self):
        """Animate window entrance"""
        self.window.attributes('-alpha', 0.0)
        self.fade_in()
    
    def fade_in(self, alpha=0.0):
        """Fade in animation"""
        alpha += 0.1
        if alpha <= 1.0:
            self.window.attributes('-alpha', alpha)
            self.window.after(30, lambda: self.fade_in(alpha))
    
    def update_status_indicator(self, active=False):
        """Update status indicator"""
        self.status_indicator.delete("all")
        color = self.colors['success'] if active else self.colors['text_secondary']
        self.status_indicator.create_oval(2, 2, 10, 10, fill=color, outline="")
        self.status_label.config(
            text="Live" if active else "Ready",
            fg=color
        )
    
    def toggle_camera(self):
        """Toggle camera on/off"""
        if not self.is_capturing:
            self.start_camera()
        else:
            self.stop_camera()
    
    def start_camera(self):
        """Start camera for attendance"""
        subject = self.subject_entry.get()
        if not subject or subject == "Enter subject name...":
            messagebox.showwarning("Missing Information", "Please enter subject name!")
            return
        
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Camera Error", "Could not open camera!")
            return
        
        self.is_capturing = True
        self.start_btn.config(text="⏸ Stop Recognition", bg=self.colors['danger'])
        self.add_button_hover(self.start_btn, self.colors['danger'], '#dc2626')
        self.marked_students = set()
        self.update_status_indicator(True)
        self.accuracy_label.config(text="Scanning...")
        
        # Clear list
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        self.update_camera()
    
    def stop_camera(self):
        """Stop camera"""
        self.is_capturing = False
        if self.cap:
            self.cap.release()
        self.start_btn.config(text="🚀 Start Recognition", bg=self.colors['accent_blue'])
        self.add_button_hover(self.start_btn, self.colors['accent_blue'], self.colors['accent_purple'])
        self.update_status_indicator(False)
        self.accuracy_label.config(text="Standby")
        
        if self.marked_students:
            self.save_btn.config(state=tk.NORMAL, bg=self.colors['success'])
            self.add_button_hover(self.save_btn, self.colors['success'], '#059669')
    
    def update_camera(self):
        """Update camera feed and recognize faces"""
        if self.is_capturing and self.cap:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                
                # Recognize faces
                recognized = self.face_system.recognize_face(frame)
                
                if recognized:
                    student_id, student_name, confidence = recognized
                    
                    if student_id not in self.marked_students and confidence > 0.6:
                        self.marked_students.add(student_id)
                        self.add_student_to_list(student_id, student_name)
                        self.present_count.config(text=str(len(self.marked_students)))
                        self.accuracy_label.config(text=f"✓ {int(confidence*100)}% Match")
                        
                        # Draw on frame
                        cv2.rectangle(frame, (10, 10), (300, 80), (16, 185, 129), -1)
                        cv2.putText(frame, f"Marked: {student_name}", (20, 50),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Add overlay info
                cv2.rectangle(frame, (10, frame.shape[0]-60), (250, frame.shape[0]-10),
                            (59, 130, 246), -1)
                cv2.putText(frame, f"Present: {len(self.marked_students)}", (20, frame.shape[0]-30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                
                # Convert and display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                
                # Get camera label dimensions
                label_width = self.camera_label.winfo_width()
                label_height = self.camera_label.winfo_height()
                
                # Only resize if we have valid dimensions
                if label_width > 1 and label_height > 1:
                    # Calculate aspect ratio
                    img_aspect = img.width / img.height
                    label_aspect = label_width / label_height
                    
                    if img_aspect > label_aspect:
                        # Image is wider, fit to width
                        new_width = label_width
                        new_height = int(new_width / img_aspect)
                    else:
                        # Image is taller, fit to height
                        new_height = label_height
                        new_width = int(new_height * img_aspect)
                    
                    img = img.resize((new_width, new_height), Image.LANCZOS)
                
                photo = ImageTk.PhotoImage(image=img)
                
                self.camera_label.config(image=photo, text="", compound=tk.CENTER)
                self.camera_label.image = photo
            
            self.window.after(100, self.update_camera)
    
    def save_attendance(self):
        """Save attendance records"""
        subject = self.subject_entry.get()
        if subject == "Enter subject name...":
            subject = self.subject_entry.get()
        
        date = datetime.now().strftime("%Y-%m-%d")
        time = datetime.now().strftime("%H:%M:%S")
        
        if not self.marked_students:
            messagebox.showwarning("No Data", "No students marked present!")
            return
        
        try:
            for student_id in self.marked_students:
                student_name = self.db.get_student_name(student_id)
                self.db.save_attendance(student_id, student_name, subject, date, time, "Present")
            
            messagebox.showinfo(
                "Success",
                f"✓ Attendance saved successfully!\n\n"
                f"Students marked: {len(self.marked_students)}\n"
                f"Subject: {subject}\n"
                f"Date: {date}"
            )
            self.window.destroy()
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save attendance:\n{str(e)}")
    
    def on_close(self):
        """Handle window close"""
        # Unbind mousewheel before destroying to prevent TclError
        try:
            self._canvas.unbind_all("<MouseWheel>")
        except Exception:
            pass
        if self.cap:
            self.cap.release()
        self.window.destroy()