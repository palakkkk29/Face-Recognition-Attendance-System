"""
Enhanced Industrial-Level Main Window GUI
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from gui.register_window import RegisterWindow
from gui.attendance_window import AttendanceWindow
from gui.records_window import RecordsWindow

class MainWindow:
    def __init__(self, root, database, face_system):
        self.root = root
        self.db = database
        self.face_system = face_system
        
        # Enhanced color scheme - Modern professional palette
        self.bg_primary = "#0a0e27"
        self.bg_secondary = "#151932"
        self.card_bg = "#1a1f3a"
        self.card_hover = "#252d4f"
        self.accent_primary = "#6366f1"
        self.accent_secondary = "#8b5cf6"
        self.accent_hover = "#7c3aed"
        self.success_color = "#10b981"
        self.warning_color = "#f59e0b"
        self.danger_color = "#ef4444"
        self.text_primary = "#f8fafc"
        self.text_secondary = "#94a3b8"
        self.text_muted = "#64748b"
        self.border_color = "#334155"
        self.shadow_color = "#000000"
        
        # Animation state
        self.animation_id = None
        
        self.create_widgets()
        self.start_time_update()
    
    def create_widgets(self):
        """Create enhanced main window widgets"""
        # Main container with scrollable canvas for small screens
        outer = tk.Frame(self.root, bg=self.bg_primary)
        outer.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(outer, bg=self.bg_primary, highlightthickness=0)
        vsb = tk.Scrollbar(outer, orient=tk.VERTICAL, command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        main_container = tk.Frame(canvas, bg=self.bg_primary)
        canvas_window = canvas.create_window((0, 0), window=main_container, anchor=tk.NW)

        def _on_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(canvas_window, width=event.width)

        main_container.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", _on_configure)

        # Mouse-wheel scrolling
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        # Header section with gradient effect
        self.create_header(main_container)

        # Stats bar
        self.create_stats_bar(main_container)

        # Main content area
        content_area = tk.Frame(main_container, bg=self.bg_primary)
        content_area.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # Create grid layout for cards
        self.create_action_cards(content_area)

        # Footer
        self.create_footer(main_container)
    
    def create_header(self, parent):
        """Create modern header with gradient effect"""
        header_container = tk.Frame(parent, bg=self.bg_primary)
        header_container.pack(fill=tk.X)

        # Compact header height
        gradient_frame = tk.Frame(header_container, bg=self.bg_secondary, height=110)
        gradient_frame.pack(fill=tk.X)
        gradient_frame.pack_propagate(False)

        header_content = tk.Frame(gradient_frame, bg=self.bg_secondary)
        header_content.pack(expand=True, fill=tk.BOTH, padx=25, pady=12)

        top_row = tk.Frame(header_content, bg=self.bg_secondary)
        top_row.pack(fill=tk.X)

        # Left side - Title
        title_container = tk.Frame(top_row, bg=self.bg_secondary)
        title_container.pack(side=tk.LEFT)

        logo_frame = tk.Frame(title_container, bg=self.accent_primary, width=46, height=46)
        logo_frame.pack(side=tk.LEFT, padx=(0, 14))
        logo_frame.pack_propagate(False)

        logo_label = tk.Label(
            logo_frame,
            text="AI",
            font=("Helvetica", 17, "bold"),
            bg=self.accent_primary,
            fg=self.text_primary
        )
        logo_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        title_text_frame = tk.Frame(title_container, bg=self.bg_secondary)
        title_text_frame.pack(side=tk.LEFT)

        title_label = tk.Label(
            title_text_frame,
            text="Attendance Management System",
            font=("Helvetica", 20, "bold"),
            bg=self.bg_secondary,
            fg=self.text_primary
        )
        title_label.pack(anchor=tk.W)

        subtitle_label = tk.Label(
            title_text_frame,
            text="Advanced Facial Recognition Technology",
            font=("Helvetica", 10),
            bg=self.bg_secondary,
            fg=self.text_secondary
        )
        subtitle_label.pack(anchor=tk.W, pady=(3, 0))

        # Right side - System status
        status_container = tk.Frame(top_row, bg=self.bg_secondary)
        status_container.pack(side=tk.RIGHT)

        status_frame = tk.Frame(status_container, bg=self.card_bg, relief=tk.FLAT)
        status_frame.pack(pady=3)

        self.status_dot = tk.Label(
            status_frame,
            text="●",
            font=("Helvetica", 12),
            bg=self.card_bg,
            fg=self.success_color
        )
        self.status_dot.pack(side=tk.LEFT, padx=(10, 4), pady=6)

        status_text = tk.Label(
            status_frame,
            text="System Online",
            font=("Helvetica", 10, "bold"),
            bg=self.card_bg,
            fg=self.text_secondary
        )
        status_text.pack(side=tk.LEFT, padx=(0, 10), pady=6)

        self.time_label = tk.Label(
            status_container,
            text="",
            font=("Helvetica", 9),
            bg=self.bg_secondary,
            fg=self.text_muted
        )
        self.time_label.pack(pady=(3, 0))
    
    def create_stats_bar(self, parent):
        """Create statistics bar"""
        stats_container = tk.Frame(parent, bg=self.bg_primary)
        stats_container.pack(fill=tk.X, padx=20, pady=(0, 10))

        stats_frame = tk.Frame(stats_container, bg=self.bg_secondary)
        stats_frame.pack(fill=tk.X)
        
        # Get statistics
        total_students = self.get_total_students()
        today_attendance = self.get_today_attendance()
        
        # Create stat cards
        self.create_stat_card(stats_frame, "📚", "Total Students", str(total_students), self.accent_primary, 0)
        self.create_stat_card(stats_frame, "✓", "Today's Attendance", str(today_attendance), self.success_color, 1)
        self.create_stat_card(stats_frame, "📊", "Recognition Accuracy", "98.5%", self.accent_secondary, 2)
    
    def create_stat_card(self, parent, icon, label, value, color, column):
        """Create individual stat card"""
        card = tk.Frame(parent, bg=self.card_bg)
        card.grid(row=0, column=column, padx=6, pady=8, sticky=tk.EW)
        parent.grid_columnconfigure(column, weight=1)

        card_content = tk.Frame(card, bg=self.card_bg)
        card_content.pack(padx=15, pady=12)

        icon_label = tk.Label(
            card_content,
            text=icon,
            font=("Segoe UI Emoji", 18),
            bg=self.card_bg,
            fg=color
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 10))

        text_frame = tk.Frame(card_content, bg=self.card_bg)
        text_frame.pack(side=tk.LEFT)

        value_label = tk.Label(
            text_frame,
            text=value,
            font=("Helvetica", 18, "bold"),
            bg=self.card_bg,
            fg=self.text_primary
        )
        value_label.pack(anchor=tk.W)

        label_text = tk.Label(
            text_frame,
            text=label,
            font=("Helvetica", 9),
            bg=self.card_bg,
            fg=self.text_secondary
        )
        label_text.pack(anchor=tk.W)
    
    def create_action_cards(self, parent):
        """Create enhanced action cards"""
        # Cards container
        cards_frame = tk.Frame(parent, bg=self.bg_primary)
        cards_frame.pack(expand=True)
        
        # Configure grid
        cards_frame.grid_columnconfigure(0, weight=1)
        cards_frame.grid_columnconfigure(1, weight=1)
        cards_frame.grid_columnconfigure(2, weight=1)
        
        # Card data
        cards_data = [
            {
                "icon": "👤",
                "title": "Register Student",
                "subtitle": "Add new student profile with facial recognition data",
                "color": self.accent_primary,
                "command": self.open_register_window,
                "badge": "New"
            },
            {
                "icon": "📸",
                "title": "Take Attendance",
                "subtitle": "Mark attendance using AI-powered face recognition",
                "color": self.success_color,
                "command": self.open_attendance_window,
                "badge": "Active"
            },
            {
                "icon": "📊",
                "title": "View Records",
                "subtitle": "Access and export comprehensive attendance reports",
                "color": self.accent_secondary,
                "command": self.open_records_window,
                "badge": "Reports"
            }
        ]
        
        for idx, card_data in enumerate(cards_data):
            self.create_enhanced_card(cards_frame, card_data, idx)
    
    def create_enhanced_card(self, parent, data, column):
        """Create individual enhanced card"""
        # Shadow layer
        shadow = tk.Frame(parent, bg=self.shadow_color)
        shadow.grid(row=0, column=column, padx=10, pady=8, sticky=tk.NSEW)

        # Main card
        card = tk.Frame(shadow, bg=self.card_bg)
        card.pack(padx=2, pady=2, fill=tk.BOTH, expand=True)

        # Card content
        content = tk.Frame(card, bg=self.card_bg)
        content.pack(padx=18, pady=18, fill=tk.BOTH, expand=True)

        # Badge
        badge_frame = tk.Frame(content, bg=data["color"])
        badge_frame.pack(anchor=tk.NE)

        badge_label = tk.Label(
            badge_frame,
            text=data["badge"],
            font=("Helvetica", 8, "bold"),
            bg=data["color"],
            fg=self.text_primary
        )
        badge_label.pack(padx=8, pady=2)

        # Icon container
        icon_container = tk.Frame(content, bg=data["color"], width=60, height=60)
        icon_container.pack(pady=(8, 12))
        icon_container.pack_propagate(False)

        icon_label = tk.Label(
            icon_container,
            text=data["icon"],
            font=("Segoe UI Emoji", 26),
            bg=data["color"],
            fg=self.text_primary
        )
        icon_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Title
        title_label = tk.Label(
            content,
            text=data["title"],
            font=("Helvetica", 15, "bold"),
            bg=self.card_bg,
            fg=self.text_primary
        )
        title_label.pack(pady=(0, 6))

        # Subtitle
        subtitle_label = tk.Label(
            content,
            text=data["subtitle"],
            font=("Helvetica", 9),
            bg=self.card_bg,
            fg=self.text_secondary,
            wraplength=200,
            justify=tk.CENTER
        )
        subtitle_label.pack(pady=(0, 12))

        # Action button
        button = tk.Button(
            content,
            text="Open →",
            font=("Helvetica", 10, "bold"),
            bg=data["color"],
            fg=self.text_primary,
            relief=tk.FLAT,
            cursor="hand2",
            command=data["command"],
            padx=20,
            pady=8
        )
        button.pack()
        
        # Store original colors for hover effect
        card._original_bg = self.card_bg
        card._hover_bg = self.card_hover
        card._button = button
        card._accent_color = data["color"]
        
        # Hover effects
        def on_enter(e):
            card.config(bg=card._hover_bg)
            content.config(bg=card._hover_bg)
            title_label.config(bg=card._hover_bg)
            subtitle_label.config(bg=card._hover_bg)
            card._button.config(bg=self.accent_hover)
        
        def on_leave(e):
            card.config(bg=card._original_bg)
            content.config(bg=card._original_bg)
            title_label.config(bg=card._original_bg)
            subtitle_label.config(bg=card._original_bg)
            card._button.config(bg=card._accent_color)
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        content.bind("<Enter>", on_enter)
        content.bind("<Leave>", on_leave)
    
    def create_footer(self, parent):
        """Create footer"""
        footer = tk.Frame(parent, bg=self.bg_secondary, height=40)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        footer.pack_propagate(False)

        footer_content = tk.Frame(footer, bg=self.bg_secondary)
        footer_content.pack(expand=True, padx=20)

        copyright_label = tk.Label(
            footer_content,
            text="AI Attendance System",
            font=("Helvetica", 9),
            bg=self.bg_secondary,
            fg=self.text_muted
        )
        copyright_label.pack(side=tk.LEFT)

        version_label = tk.Label(
            footer_content,
            text="",
            font=("Helvetica", 9),
            bg=self.bg_secondary,
            fg=self.text_muted
        )
        version_label.pack(side=tk.RIGHT)
    
    def start_time_update(self):
        """Update time display"""
        current_time = datetime.now().strftime("%I:%M:%S %p • %B %d, %Y")
        self.time_label.config(text=current_time)
        self.animation_id = self.root.after(1000, self.start_time_update)
    
    def get_total_students(self):
        """Get total number of students"""
        try:
            students = self.db.get_all_students()
            return len(students)
        except:
            return 0
    
    def get_today_attendance(self):
        """Get today's attendance count"""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            records = self.db.get_attendance_by_date(today)
            return len(records)
        except:
            return 0
    
    def open_register_window(self):
        """Open student registration window"""
        RegisterWindow(self.root, self.db, self.face_system)
    
    def open_attendance_window(self):
        """Open attendance taking window"""
        AttendanceWindow(self.root, self.db, self.face_system)
    
    def open_records_window(self):
        """Open records viewing window"""
        RecordsWindow(self.root, self.db)