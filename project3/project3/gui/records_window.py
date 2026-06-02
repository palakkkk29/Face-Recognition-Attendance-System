"""
Enhanced Records Viewing Window with Improved UI and Fixed Date Search
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import csv

class RecordsWindow:
    def __init__(self, parent, database):
        self.window = tk.Toplevel(parent)
        self.window.title("View Records")
        self.window.configure(bg="#0a0e27")
        self.window.resizable(True, True)

        # Responsive sizing: 92% of screen, capped at 1200×780
        sw = self.window.winfo_screenwidth()
        sh = self.window.winfo_screenheight()
        w = min(int(sw * 0.92), 1200)
        h = min(int(sh * 0.92), 780)
        self.window.geometry(f"{w}x{h}")
        self.window.minsize(650, 450)
        
        self.db = database
        
        # Enhanced color scheme
        self.bg_color = "#0a0e27"
        self.card_color = "#1a1f3a"
        self.accent_color = "#2d3561"
        self.highlight_color = "#6c63ff"
        self.success_color = "#00d9ff"
        self.warning_color = "#ff6b9d"
        self.text_color = "#e8e9f3"
        self.text_secondary = "#a0a4b8"
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create enhanced records window widgets"""
        # Header
        header_frame = tk.Frame(self.window, bg=self.bg_color, height=55)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)

        title = tk.Label(
            header_frame,
            text="📊 Attendance Records",
            font=("Segoe UI", 18, "bold"),
            bg=self.bg_color,
            fg=self.text_color
        )
        title.pack(pady=12)

        # --- Bottom button bar pinned FIRST so it's always visible ---
        button_frame = tk.Frame(self.window, bg=self.bg_color)
        button_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)

        tk.Button(
            button_frame,
            text="👥 View All Students",
            font=("Segoe UI", 10, "bold"),
            bg=self.accent_color,
            fg=self.text_color,
            relief=tk.FLAT,
            padx=18,
            pady=9,
            command=self.view_students,
            cursor="hand2",
            activebackground=self.card_color,
            activeforeground=self.text_color
        ).pack(side=tk.LEFT, padx=8)

        tk.Button(
            button_frame,
            text="📊 Export to CSV",
            font=("Segoe UI", 10, "bold"),
            bg=self.success_color,
            fg=self.bg_color,
            relief=tk.FLAT,
            padx=18,
            pady=9,
            command=self.export_csv,
            cursor="hand2",
            activebackground="#00c4e6",
            activeforeground=self.bg_color
        ).pack(side=tk.LEFT, padx=8)

        tk.Button(
            button_frame,
            text="🔄 Refresh",
            font=("Segoe UI", 10, "bold"),
            bg=self.warning_color,
            fg=self.text_color,
            relief=tk.FLAT,
            padx=18,
            pady=9,
            command=self.load_records,
            cursor="hand2",
            activebackground="#ff5687",
            activeforeground=self.text_color
        ).pack(side=tk.LEFT, padx=8)

        # Thin separator above buttons
        sep = tk.Frame(self.window, bg="#2d3548", height=1)
        sep.pack(side=tk.BOTTOM, fill=tk.X)

        # --- Scrollable content area ---
        content_frame = tk.Frame(self.window, bg=self.bg_color)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 5))

        # Filter card
        filter_card = tk.Frame(content_frame, bg=self.card_color, relief=tk.FLAT)
        filter_card.pack(fill=tk.X, pady=(0, 12))

        filter_inner = tk.Frame(filter_card, bg=self.card_color)
        filter_inner.pack(fill=tk.X, padx=20, pady=14)

        # Filter title
        tk.Label(
            filter_inner,
            text="🔍 Search Filters",
            font=("Segoe UI", 13, "bold"),
            bg=self.card_color,
            fg=self.text_color
        ).grid(row=0, column=0, columnspan=6, pady=(0, 10), sticky=tk.W)

        # Subject filter
        tk.Label(
            filter_inner,
            text="Subject:",
            font=("Segoe UI", 10),
            bg=self.card_color,
            fg=self.text_secondary
        ).grid(row=1, column=0, padx=(0, 8), pady=4, sticky=tk.W)

        subject_frame = tk.Frame(filter_inner, bg=self.accent_color, highlightthickness=1,
                                highlightbackground=self.highlight_color)
        subject_frame.grid(row=1, column=1, padx=(0, 16), pady=4, sticky=tk.EW)

        self.subject_filter = tk.Entry(
            subject_frame,
            font=("Segoe UI", 10),
            bg=self.accent_color,
            fg=self.text_color,
            insertbackground=self.highlight_color,
            relief=tk.FLAT,
            bd=0
        )
        self.subject_filter.pack(padx=10, pady=6, fill=tk.BOTH)

        # Date filter
        tk.Label(
            filter_inner,
            text="Date (YYYY-MM-DD):",
            font=("Segoe UI", 10),
            bg=self.card_color,
            fg=self.text_secondary
        ).grid(row=1, column=2, padx=(0, 8), pady=4, sticky=tk.W)

        date_frame = tk.Frame(filter_inner, bg=self.accent_color, highlightthickness=1,
                             highlightbackground=self.highlight_color)
        date_frame.grid(row=1, column=3, padx=(0, 16), pady=4, sticky=tk.EW)

        self.date_filter = tk.Entry(
            date_frame,
            font=("Segoe UI", 10),
            bg=self.accent_color,
            fg=self.text_color,
            insertbackground=self.highlight_color,
            relief=tk.FLAT,
            bd=0
        )
        self.date_filter.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_filter.pack(padx=10, pady=6, fill=tk.BOTH)

        # Search button
        search_btn = tk.Button(
            filter_inner,
            text="🔎 Search",
            font=("Segoe UI", 10, "bold"),
            bg=self.highlight_color,
            fg=self.text_color,
            relief=tk.FLAT,
            padx=18,
            pady=8,
            command=self.load_records,
            cursor="hand2",
            activebackground="#5753d9",
            activeforeground=self.text_color
        )
        search_btn.grid(row=1, column=4, padx=8, pady=4)

        # Clear button
        clear_btn = tk.Button(
            filter_inner,
            text="✖ Clear",
            font=("Segoe UI", 10),
            bg=self.accent_color,
            fg=self.text_secondary,
            relief=tk.FLAT,
            padx=14,
            pady=8,
            command=self.clear_filters,
            cursor="hand2",
            activebackground=self.card_color,
            activeforeground=self.text_color
        )
        clear_btn.grid(row=1, column=5, padx=4, pady=4)

        filter_inner.columnconfigure(1, weight=1)
        filter_inner.columnconfigure(3, weight=1)

        # Records info label
        self.info_label = tk.Label(
            content_frame,
            text="",
            font=("Segoe UI", 10),
            bg=self.bg_color,
            fg=self.text_secondary
        )
        self.info_label.pack(anchor=tk.W, pady=(0, 8))

        # Treeview card
        tree_card = tk.Frame(content_frame, bg=self.card_color, relief=tk.FLAT)
        tree_card.pack(fill=tk.BOTH, expand=True)

        tree_frame = tk.Frame(tree_card, bg=self.card_color)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Scrollbars
        y_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        y_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        x_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        x_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

        # Treeview styling
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                       background=self.accent_color,
                       foreground=self.text_color,
                       fieldbackground=self.accent_color,
                       borderwidth=0,
                       rowheight=30,
                       font=("Segoe UI", 10))
        style.configure("Custom.Treeview.Heading",
                       background=self.card_color,
                       foreground=self.text_color,
                       borderwidth=0,
                       font=("Segoe UI", 10, "bold"))
        style.map('Custom.Treeview',
                 background=[('selected', self.highlight_color)],
                 foreground=[('selected', self.text_color)])

        self.tree = ttk.Treeview(
            tree_frame,
            columns=("ID", "Name", "Subject", "Date", "Time", "Status"),
            show="headings",
            yscrollcommand=y_scrollbar.set,
            xscrollcommand=x_scrollbar.set,
            style="Custom.Treeview"
        )

        y_scrollbar.config(command=self.tree.yview)
        x_scrollbar.config(command=self.tree.xview)

        self.tree.heading("ID", text="🆔 Student ID")
        self.tree.heading("Name", text="👤 Name")
        self.tree.heading("Subject", text="📚 Subject")
        self.tree.heading("Date", text="📅 Date")
        self.tree.heading("Time", text="🕐 Time")
        self.tree.heading("Status", text="✓ Status")

        self.tree.column("ID", width=120, anchor=tk.CENTER)
        self.tree.column("Name", width=200)
        self.tree.column("Subject", width=180)
        self.tree.column("Date", width=120, anchor=tk.CENTER)
        self.tree.column("Time", width=100, anchor=tk.CENTER)
        self.tree.column("Status", width=120, anchor=tk.CENTER)

        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.tag_configure('oddrow', background=self.accent_color)
        self.tree.tag_configure('evenrow', background=self.card_color)

        # Load initial records
        self.load_records()
    
    def clear_filters(self):
        """Clear all filters and show all records"""
        self.subject_filter.delete(0, tk.END)
        self.date_filter.delete(0, tk.END)
        self.load_records()
    
    def load_records(self):
        """Load attendance records with proper date handling"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get filter values (strip whitespace)
        subject = self.subject_filter.get().strip()
        date = self.date_filter.get().strip()
        
        # If date is empty, pass None to get all records
        if not date:
            date = None
        
        # Get records from database
        try:
            records = self.db.get_attendance_records(subject if subject else None, date)
            
            # Insert records with alternating colors
            for idx, record in enumerate(records):
                tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
                self.tree.insert("", tk.END, values=record, tags=(tag,))
            
            # Update info label
            filter_text = []
            if subject:
                filter_text.append(f"Subject: {subject}")
            if date:
                filter_text.append(f"Date: {date}")
            
            filter_info = " | ".join(filter_text) if filter_text else "All records"
            self.info_label.config(
                text=f"📋 Showing {len(records)} record(s) - {filter_info}"
            )
            
            if len(records) == 0:
                messagebox.showinfo(
                    "No Records", 
                    "No attendance records found for the selected filters.\n\n"
                    "Tips:\n"
                    "• Check if the date format is correct (YYYY-MM-DD)\n"
                    "• Try clearing filters to see all records\n"
                    "• Verify that attendance was recorded for this date"
                )
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load records: {str(e)}")
            self.info_label.config(text="❌ Error loading records")
    
    def view_students(self):
        """View all registered students with enhanced UI"""
        student_window = tk.Toplevel(self.window)
        student_window.title("Registered Students")
        student_window.geometry("700x600")
        student_window.configure(bg=self.bg_color)
        
        # Header
        header_frame = tk.Frame(student_window, bg=self.bg_color)
        header_frame.pack(fill=tk.X, pady=(20, 10))
        
        tk.Label(
            header_frame,
            text="👥 Registered Students",
            font=("Segoe UI", 22, "bold"),
            bg=self.bg_color,
            fg=self.text_color
        ).pack()
        
        # Card frame
        card_frame = tk.Frame(student_window, bg=self.card_color)
        card_frame.pack(padx=30, pady=20, fill=tk.BOTH, expand=True)
        
        # Inner frame with padding
        inner_frame = tk.Frame(card_frame, bg=self.card_color)
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(inner_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        tree = ttk.Treeview(
            inner_frame,
            columns=("ID", "Name"),
            show="headings",
            yscrollcommand=scrollbar.set,
            style="Custom.Treeview"
        )
        scrollbar.config(command=tree.yview)
        
        tree.heading("ID", text="🆔 Student ID")
        tree.heading("Name", text="👤 Student Name")
        tree.column("ID", width=200, anchor=tk.CENTER)
        tree.column("Name", width=350)
        
        # Load students
        students = self.db.get_all_students()
        for idx, student in enumerate(students):
            tag = 'evenrow' if idx % 2 == 0 else 'oddrow'
            tree.insert("", tk.END, values=student, tags=(tag,))
        
        tree.tag_configure('oddrow', background=self.accent_color)
        tree.tag_configure('evenrow', background=self.card_color)
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Count label
        tk.Label(
            student_window,
            text=f"Total Students: {len(students)}",
            font=("Segoe UI", 11),
            bg=self.bg_color,
            fg=self.text_secondary
        ).pack(pady=(0, 20))
    
    def export_csv(self):
        """Export records to CSV"""
        subject = self.subject_filter.get().strip()
        date = self.date_filter.get().strip()
        
        # Get records
        records = self.db.get_attendance_records(
            subject if subject else None,
            date if date else None
        )
        
        if not records:
            messagebox.showwarning("No Data", "No records to export!")
            return
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_name = f"attendance_{timestamp}.csv"
        if subject and date:
            default_name = f"attendance_{subject}_{date}.csv"
        elif subject:
            default_name = f"attendance_{subject}_{timestamp}.csv"
        elif date:
            default_name = f"attendance_{date}.csv"
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=default_name
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(["Student ID", "Name", "Subject", "Date", "Time", "Status"])
                    writer.writerows(records)
                
                messagebox.showinfo(
                    "Success", 
                    f"✅ Records exported successfully!\n\n"
                    f"File: {filename}\n"
                    f"Records: {len(records)}"
                )
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export: {str(e)}")