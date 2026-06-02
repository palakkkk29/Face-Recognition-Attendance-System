"""
Professional Student Registration Window with Modern UI - FIXED
"""

import tkinter as tk
from tkinter import ttk, messagebox
import cv2
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import numpy as np
from pathlib import Path

class RegisterWindow:
    def __init__(self, parent, database, face_system):
        self.window = tk.Toplevel(parent)
        self.window.title("Student Registration Portal")
        self.window.configure(bg="#0a0e27")
        self.window.resizable(True, True)

        # Responsive sizing: 90% of screen, capped at 1200×800
        sw = self.window.winfo_screenwidth()
        sh = self.window.winfo_screenheight()
        w = min(int(sw * 0.92), 1200)
        h = min(int(sh * 0.92), 820)
        self.window.geometry(f"{w}x{h}")
        self.window.minsize(700, 500)
        
        self.db = database
        self.face_system = face_system
        self.cap = None
        self.captured_faces = []
        self.is_capturing = False
        
        # Modern Color Palette
        self.bg_primary = "#0a0e27"
        self.bg_secondary = "#141b3d"
        self.bg_card = "#1a2347"
        self.accent_primary = "#667eea"
        self.accent_secondary = "#764ba2"
        self.success = "#10b981"
        self.danger = "#ef4444"
        self.warning = "#f59e0b"
        self.text_primary = "#ffffff"
        self.text_secondary = "#9ca3af"
        self.border_color = "#2d3b6b"
        
        self.setup_styles()
        self.create_widgets()
        
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center window
        self.center_window()
    
    def center_window(self):
        """Center the window on screen"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """Setup custom ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Progress bar style
        style.configure("Custom.Horizontal.TProgressbar",
                       troughcolor=self.bg_secondary,
                       background=self.accent_primary,
                       borderwidth=0,
                       thickness=8)
    
    def create_widgets(self):
        """Create professional registration interface with scrollable canvas fallback"""
        # Outer frame + scrollable canvas so nothing is hidden on small screens
        outer = tk.Frame(self.window, bg=self.bg_primary)
        outer.pack(fill=tk.BOTH, expand=True)

        self._canvas = tk.Canvas(outer, bg=self.bg_primary, highlightthickness=0)
        v_scroll = tk.Scrollbar(outer, orient=tk.VERTICAL, command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=v_scroll.set)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Inner frame that holds everything
        self._inner = tk.Frame(self._canvas, bg=self.bg_primary)
        self._canvas_window = self._canvas.create_window(
            (0, 0), window=self._inner, anchor="nw"
        )

        # Make canvas scroll region update when inner frame resizes
        self._inner.bind(
            "<Configure>",
            lambda e: self._canvas.configure(
                scrollregion=self._canvas.bbox("all")
            )
        )
        # Make inner frame fill canvas width
        self._canvas.bind(
            "<Configure>",
            lambda e: self._canvas.itemconfig(
                self._canvas_window, width=e.width
            )
        )
        # Mouse-wheel scrolling
        self._canvas.bind_all("<MouseWheel>",
            lambda e: self._canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        main_container = tk.Frame(self._inner, bg=self.bg_primary)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # Header section
        header_frame = tk.Frame(main_container, bg=self.bg_secondary, height=65)
        header_frame.pack(fill=tk.X, pady=(0, 12))
        header_frame.pack_propagate(False)

        header_content = tk.Frame(header_frame, bg=self.bg_secondary)
        header_content.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        title_label = tk.Label(
            header_content,
            text="🎓 Student Registration Portal",
            font=("Segoe UI", 18, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary
        )
        title_label.pack()

        subtitle = tk.Label(
            header_content,
            text="Complete the form and capture facial data for enrollment",
            font=("Segoe UI", 9),
            bg=self.bg_secondary,
            fg=self.text_secondary
        )
        subtitle.pack(pady=(2, 0))

        # Content container with two columns
        content_frame = tk.Frame(main_container, bg=self.bg_primary)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left column - Form
        left_column = tk.Frame(content_frame, bg=self.bg_primary)
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        self.create_form_section(left_column)

        # Right column - Camera
        right_column = tk.Frame(content_frame, bg=self.bg_primary)
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.create_camera_section(right_column)
    
    def create_form_section(self, parent):
        """Create form section with modern input fields"""
        form_card = tk.Frame(parent, bg=self.bg_card, highlightthickness=1, 
                            highlightbackground=self.border_color)
        form_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Card header
        card_header = tk.Label(
            form_card,
            text="Student Information",
            font=("Segoe UI", 16, "bold"),
            bg=self.bg_card,
            fg=self.text_primary,
            anchor=tk.W
        )
        card_header.pack(fill=tk.X, padx=30, pady=(25, 20))
        
        # Form fields container
        fields_frame = tk.Frame(form_card, bg=self.bg_card)
        fields_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=(0, 25))
        
        # Student ID field
        self.create_input_field(
            fields_frame, 
            "Student ID", 
            "Enter unique student identifier",
            0
        )
        self.id_entry = self.current_entry
        
        # Student Name field
        self.create_input_field(
            fields_frame, 
            "Full Name", 
            "Enter student's complete name",
            1
        )
        self.name_entry = self.current_entry
        
        # Instructions card
        instructions_card = tk.Frame(parent, bg=self.bg_secondary, 
                                    highlightthickness=1,
                                    highlightbackground=self.border_color)
        instructions_card.pack(fill=tk.X)
        
        instructions_title = tk.Label(
            instructions_card,
            text="📋 Registration Steps",
            font=("Segoe UI", 13, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary,
            anchor=tk.W
        )
        instructions_title.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        steps = [
            "1. Fill in student ID and full name",
            "2. Click 'Start Camera' to begin capture",
            "3. Look at camera from different angles",
            "4. Wait for 50 images to be captured",
            "5. Click 'Register Student' to complete"
        ]
        
        for step in steps:
            step_label = tk.Label(
                instructions_card,
                text=step,
                font=("Segoe UI", 10),
                bg=self.bg_secondary,
                fg=self.text_secondary,
                anchor=tk.W
            )
            step_label.pack(fill=tk.X, padx=30, pady=3)
        
        tk.Label(instructions_card, bg=self.bg_secondary, height=1).pack()
    
    def create_input_field(self, parent, label_text, placeholder, row):
        """Create modern input field with label"""
        field_frame = tk.Frame(parent, bg=self.bg_card)
        field_frame.pack(fill=tk.X, pady=(0, 25))
        
        # Label
        label = tk.Label(
            field_frame,
            text=label_text,
            font=("Segoe UI", 11, "bold"),
            bg=self.bg_card,
            fg=self.text_primary,
            anchor=tk.W
        )
        label.pack(fill=tk.X, pady=(0, 8))
        
        # Entry field with border
        entry_container = tk.Frame(field_frame, bg=self.border_color, 
                                  highlightthickness=0)
        entry_container.pack(fill=tk.X)
        
        entry = tk.Entry(
            entry_container,
            font=("Segoe UI", 12),
            bg=self.bg_secondary,
            fg=self.text_primary,
            insertbackground=self.accent_primary,
            relief=tk.FLAT,
            bd=0
        )
        entry.pack(fill=tk.X, padx=2, pady=2, ipady=12, ipadx=15)
        
        # Placeholder effect
        entry.insert(0, placeholder)
        entry.config(fg=self.text_secondary)
        
        def on_focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
                entry.config(fg=self.text_primary)
        
        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg=self.text_secondary)
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        
        self.current_entry = entry
    
    def create_camera_section(self, parent):
        """Create camera section with live feed"""
        camera_card = tk.Frame(parent, bg=self.bg_card, 
                              highlightthickness=1,
                              highlightbackground=self.border_color)
        camera_card.pack(fill=tk.BOTH, expand=True)
        
        # Camera header
        camera_header = tk.Frame(camera_card, bg=self.bg_card)
        camera_header.pack(fill=tk.X, padx=15, pady=(12, 8))

        tk.Label(
            camera_header,
            text="📸 Live Camera Feed",
            font=("Segoe UI", 14, "bold"),
            bg=self.bg_card,
            fg=self.text_primary,
            anchor=tk.W
        ).pack(side=tk.LEFT)

        # Status indicator
        self.status_indicator = tk.Label(
            camera_header,
            text="● Inactive",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_card,
            fg=self.text_secondary
        )
        self.status_indicator.pack(side=tk.RIGHT)

        # Camera display – fills available space; feed will be scaled to fit
        camera_container = tk.Frame(camera_card, bg=self.bg_secondary,
                                    highlightthickness=2,
                                    highlightbackground=self.border_color)
        camera_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 8))

        self.camera_label = tk.Label(
            camera_container,
            bg=self.bg_secondary,
            text="📷\n\nCamera Inactive\n\nClick 'Start Camera' to begin",
            font=("Segoe UI", 12),
            fg=self.text_secondary
        )
        self.camera_label.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Progress section
        progress_frame = tk.Frame(camera_card, bg=self.bg_card)
        progress_frame.pack(fill=tk.X, padx=15, pady=(0, 6))

        progress_label_frame = tk.Frame(progress_frame, bg=self.bg_card)
        progress_label_frame.pack(fill=tk.X, pady=(0, 4))

        self.progress_label = tk.Label(
            progress_label_frame,
            text="Captured Images: 0/50",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_card,
            fg=self.text_primary,
            anchor=tk.W
        )
        self.progress_label.pack(side=tk.LEFT)

        self.progress_percent = tk.Label(
            progress_label_frame,
            text="0%",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_card,
            fg=self.accent_primary
        )
        self.progress_percent.pack(side=tk.RIGHT)

        self.progress_bar = ttk.Progressbar(
            progress_frame,
            style="Custom.Horizontal.TProgressbar",
            mode='determinate',
            maximum=50
        )
        self.progress_bar.pack(fill=tk.X)

        # Status message
        self.status_label = tk.Label(
            camera_card,
            text="💡 Fill in student details to get started",
            font=("Segoe UI", 9),
            bg=self.bg_card,
            fg=self.text_secondary,
            wraplength=400,
            justify=tk.CENTER
        )
        self.status_label.pack(pady=(0, 6))

        # Action buttons – always visible at bottom
        button_frame = tk.Frame(camera_card, bg=self.bg_card)
        button_frame.pack(fill=tk.X, padx=15, pady=(0, 15))

        self.camera_btn = self.create_modern_button(
            button_frame,
            "▶  Start Camera",
            self.accent_primary,
            self.toggle_camera
        )
        self.camera_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 8))

        self.register_btn = self.create_modern_button(
            button_frame,
            "✓  Register Student",
            self.success,
            self.register_student,
            disabled=True
        )
        self.register_btn.pack(side=tk.RIGHT, expand=True, fill=tk.X)
    
    def create_modern_button(self, parent, text, color, command, disabled=False):
        """Create modern styled button"""
        btn = tk.Button(
            parent,
            text=text,
            font=("Segoe UI", 11, "bold"),
            bg=color if not disabled else self.bg_secondary,
            fg=self.text_primary if not disabled else self.text_secondary,
            activebackground=color,
            activeforeground=self.text_primary,
            relief=tk.FLAT,
            bd=0,
            padx=20,
            pady=12,
            command=command,
            cursor="hand2" if not disabled else "arrow",
            state=tk.NORMAL if not disabled else tk.DISABLED
        )
        
        # Store original color for hover effects
        btn._original_color = color
        btn._is_disabled = disabled
        
        # Hover effects
        if not disabled:
            btn.bind("<Enter>", lambda e: btn.config(bg=self.lighten_color(btn._original_color)))
            btn.bind("<Leave>", lambda e: btn.config(bg=btn._original_color))
        
        return btn
    
    def lighten_color(self, color):
        """Lighten a hex color"""
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        r = min(255, r + 30)
        g = min(255, g + 30)
        b = min(255, b + 30)
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def get_entry_value(self, entry):
        """Get entry value, excluding placeholder"""
        value = entry.get()
        # Check if it's a placeholder (gray text)
        if entry.cget('fg') == self.text_secondary:
            return ""
        return value
    
    def toggle_camera(self):
        """Toggle camera on/off"""
        if not self.is_capturing:
            self.start_camera()
        else:
            self.stop_camera()
    
    def update_button_style(self, button, text, color):
        """Update button style safely without affecting layout"""
        button.config(text=text, bg=color)
        button._original_color = color
        
        # Unbind old events
        button.unbind("<Enter>")
        button.unbind("<Leave>")
        
        # Rebind hover events with new color
        button.bind("<Enter>", lambda e: button.config(bg=self.lighten_color(color)))
        button.bind("<Leave>", lambda e: button.config(bg=color))
    
    def start_camera(self):
        """Start camera capture"""
        student_id = self.get_entry_value(self.id_entry)
        student_name = self.get_entry_value(self.name_entry)
        
        if not student_id or not student_name:
            messagebox.showwarning(
                "Missing Information", 
                "Please enter both Student ID and Full Name first!",
                parent=self.window
            )
            return
        
        if self.db.student_exists(student_id):
            messagebox.showerror(
                "Duplicate Entry", 
                "A student with this ID already exists!",
                parent=self.window
            )
            return
        
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror(
                "Camera Error", 
                "Could not access camera! Please check connection.",
                parent=self.window
            )
            return
        
        self.is_capturing = True
        
        # Update button style using the new method
        self.update_button_style(self.camera_btn, "■  Stop Camera", self.danger)
        
        self.status_indicator.config(text="● Recording", fg=self.danger)
        self.status_label.config(
            text="📸 Look at the camera from different angles",
            fg=self.text_primary
        )
        self.captured_faces = []
        self.progress_bar['value'] = 0
        self.update_camera()
    
    def stop_camera(self):
        """Stop camera capture"""
        self.is_capturing = False
        if self.cap:
            self.cap.release()
        
        # Update button style using the new method
        self.update_button_style(self.camera_btn, "▶  Start Camera", self.accent_primary)
        
        self.status_indicator.config(text="● Inactive", fg=self.text_secondary)
        
        if len(self.captured_faces) >= 20:
            self.status_label.config(
                text=f"✓ Successfully captured {len(self.captured_faces)} images! Ready to register.",
                fg=self.success
            )
            self.register_btn.config(
                state=tk.NORMAL,
                bg=self.success,
                fg=self.text_primary,
                cursor="hand2"
            )
            self.register_btn._original_color = self.success
            self.register_btn._is_disabled = False
            
            # Enable hover effects for register button
            self.register_btn.unbind("<Enter>")
            self.register_btn.unbind("<Leave>")
            self.register_btn.bind("<Enter>", lambda e: self.register_btn.config(bg=self.lighten_color(self.success)))
            self.register_btn.bind("<Leave>", lambda e: self.register_btn.config(bg=self.success))
        else:
            self.status_label.config(
                text="⚠ Not enough images captured. Please try again.",
                fg=self.warning
            )
    
    def update_camera(self):
        """Update camera feed with modern overlay"""
        if self.is_capturing and self.cap:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                face_locations = self.face_system.detect_faces(frame)
                
                # Draw face detection boxes with modern style
                for (top, right, bottom, left) in face_locations:
                    # Main rectangle
                    cv2.rectangle(frame, (left, top), (right, bottom), 
                                (102, 126, 234), 3)
                    
                    # Corner accents
                    corner_length = 20
                    cv2.line(frame, (left, top), (left + corner_length, top), 
                            (102, 126, 234), 5)
                    cv2.line(frame, (left, top), (left, top + corner_length), 
                            (102, 126, 234), 5)
                    cv2.line(frame, (right, top), (right - corner_length, top), 
                            (102, 126, 234), 5)
                    cv2.line(frame, (right, top), (right, top + corner_length), 
                            (102, 126, 234), 5)
                    
                    if len(self.captured_faces) < 50:
                        face_img = frame[top:bottom, left:right]
                        if face_img.size > 0:
                            self.captured_faces.append(face_img)
                
                # Update progress
                progress = len(self.captured_faces)
                self.progress_bar['value'] = progress
                self.progress_label.config(text=f"Captured Images: {progress}/50")
                self.progress_percent.config(text=f"{int((progress/50)*100)}%")
                
                # Modern overlay
                overlay = frame.copy()
                cv2.rectangle(overlay, (10, 10), (300, 80), (10, 14, 39), -1)
                cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
                
                cv2.putText(frame, f"Captured: {progress}/50", (20, 45),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (102, 126, 234), 2)
                cv2.putText(frame, f"{int((progress/50)*100)}% Complete", (20, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                
                # Convert and display – scale to fit the actual widget width
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)

                # Determine available width from the label widget
                lbl_w = self.camera_label.winfo_width()
                lbl_h = self.camera_label.winfo_height()
                if lbl_w > 10 and lbl_h > 10:
                    # Fit frame inside label while keeping aspect ratio
                    orig_w, orig_h = img.size
                    ratio = min(lbl_w / orig_w, lbl_h / orig_h)
                    new_w = max(1, int(orig_w * ratio))
                    new_h = max(1, int(orig_h * ratio))
                else:
                    new_w, new_h = 480, 360
                img = img.resize((new_w, new_h), Image.LANCZOS)

                photo = ImageTk.PhotoImage(image=img)
                self.camera_label.config(image=photo, text="")
                self.camera_label.image = photo
                
                if len(self.captured_faces) >= 50:
                    self.stop_camera()
            
            self.window.after(10, self.update_camera)
    
    def register_student(self):
        """Register the student with validation"""
        student_id = self.get_entry_value(self.id_entry)
        student_name = self.get_entry_value(self.name_entry)
        
        if len(self.captured_faces) < 20:
            messagebox.showwarning(
                "Insufficient Data", 
                "Please capture at least 20 facial images!",
                parent=self.window
            )
            return
        
        # Show processing state
        self.register_btn.config(state=tk.DISABLED, text="⏳ Processing...")
        self.status_label.config(
            text="⚙ Training recognition model... Please wait",
            fg=self.warning
        )
        self.window.update()
        
        try:
            # Save to database
            self.db.add_student(student_id, student_name)
            
            # Train model
            self.face_system.train_model(student_id, student_name, self.captured_faces)
            
            # Success
            messagebox.showinfo(
                "Registration Complete", 
                f"✓ Student {student_name} has been successfully registered!\n\nID: {student_id}",
                parent=self.window
            )
            self.window.destroy()
        
        except Exception as e:
            messagebox.showerror(
                "Registration Failed", 
                f"An error occurred during registration:\n\n{str(e)}",
                parent=self.window
            )
            self.register_btn.config(state=tk.NORMAL, text="✓  Register Student")
            self.status_label.config(
                text="❌ Registration failed. Please try again.",
                fg=self.danger
            )
    
    def on_close(self):
        """Clean up on window close"""
        # Unbind mousewheel before destroying to prevent TclError
        try:
            self._canvas.unbind_all("<MouseWheel>")
        except Exception:
            pass
        if self.cap:
            self.cap.release()
        self.window.destroy()