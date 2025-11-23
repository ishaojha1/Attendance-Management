import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import csv
import json
import os
from pathlib import Path

# Import the manager
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.attendance_manager import AttendanceManager


class AttendanceDialog(tk.Toplevel):
    """Dialog for marking and viewing attendance."""
    
    def __init__(self, parent, manager: AttendanceManager, selected_date: Optional[date] = None):
        """Initialize the attendance dialog.
        
        Args:
            parent: Parent window
            manager: AttendanceManager instance
            selected_date: Optional date to display attendance for (defaults to today)
        """
        super().__init__(parent)
        self.manager = manager
        self.selected_date = selected_date or date.today()
        self.attendance_data = {}
        
        self.title(f"Mark Attendance - {self.selected_date}")
        self.geometry("800x600")
        self.minsize(600, 400)
        
        # Configure styles
        self._setup_styles()
        
        # Create UI
        self._create_widgets()
        
        # Load attendance data
        self._load_attendance()
        
        # Make the dialog modal
        self.transient(parent)
        self.grab_set()
        
        # Center the window
        self._center_window()
    
    def _setup_styles(self):
        """Configure ttk styles."""
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'))
        style.configure("TButton", padding=5)
        style.configure("Header.TFrame", background="#f0f0f0")
        
        # Configure tags for row styling
        style.configure('Treeview', rowheight=25)
        self.tree.tag_configure('present', foreground='green', font=('Helvetica', 9, 'bold'))
        self.tree.tag_configure('absent', foreground='red')
        
        # Configure the action button style
        style.configure('Treeview.Button', padding=2)
        style.map('Treeview.Button',
                 background=[('active', 'lightblue')],
                 relief=[('pressed', 'sunken'), ('!pressed', 'raised')])
        style.configure("Absent.TLabel", foreground="red")
    
    def _create_widgets(self):
        """Create and arrange all UI widgets."""
        # Main container
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = ttk.Frame(main_frame, style="Header.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Date navigation
        nav_frame = ttk.Frame(header_frame)
        nav_frame.pack(side=tk.LEFT, padx=10, pady=5)
        
        ttk.Button(
            nav_frame, 
            text="◀", 
            width=3,
            command=self._previous_date
        ).pack(side=tk.LEFT, padx=2)
        
        self.date_label = ttk.Label(
            nav_frame, 
            text=self.selected_date.strftime("%A, %B %d, %Y"),
            font=('Helvetica', 10, 'bold')
        )
        self.date_label.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(
            nav_frame, 
            text="▶", 
            width=3,
            command=self._next_date
        ).pack(side=tk.LEFT, padx=2)
        
        # Buttons
        btn_frame = ttk.Frame(header_frame)
        btn_frame.pack(side=tk.RIGHT, padx=10, pady=5)
        
        ttk.Button(
            btn_frame, 
            text="Mark All Present", 
            command=self._mark_all_present
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            btn_frame, 
            text="Mark All Absent", 
            command=self._mark_all_absent
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(btn_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        ttk.Button(
            btn_frame, 
            text="Save", 
            style="Accent.TButton",
            command=self._save_attendance
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            btn_frame, 
            text="Close", 
            command=self.destroy
        ).pack(side=tk.LEFT, padx=2)
        
        # Search frame
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._on_search)
        
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        # Attendance treeview
        self._create_attendance_tree(main_frame)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        
        status_bar = ttk.Label(
            main_frame, 
            textvariable=self.status_var,
            relief=tk.SUNKEN, 
            anchor=tk.W
        )
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        # Bind keyboard shortcuts
        self.bind("<Control-s>", lambda e: self._save_attendance())
        self.bind("<Escape>", lambda e: self.destroy())
        
        # Set focus to search box
        search_entry.focus_set()
    
    def _create_attendance_tree(self, parent):
        """Create the treeview for displaying attendance."""
        # Create a frame for the treeview and scrollbars
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Vertical scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Horizontal scrollbar
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Create the treeview
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('roll', 'name', 'status', 'action'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            selectmode='browse'
        )
        
        # Configure the scrollbars
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        # Define columns
        self.tree.heading('roll', text='Roll Number', command=lambda: self._sort_column('roll', False))
        self.tree.heading('name', text='Name', command=lambda: self._sort_column('name', False))
        self.tree.heading('status', text='Status', command=lambda: self._sort_column('status', False))
        self.tree.heading('action', text='Action')
        
        # Set column widths
        self.tree.column('roll', width=120, anchor=tk.W)
        self.tree.column('name', width=250, anchor=tk.W)
        self.tree.column('status', width=100, anchor=tk.CENTER)
        self.tree.column('action', width=100, anchor=tk.CENTER)
        
        # Pack the treeview
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Bind double-click to toggle status
        self.tree.bind('<Double-1>', self._on_item_double_click)
        self.tree.bind('<Return>', self._on_item_double_click)
        self.tree.bind('<space>', self._on_space_press)
    
    def _center_window(self):
        """Center the window on the screen."""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _sort_column(self, col: str, is_numeric: bool = False):
        """Sort tree contents when a column header is clicked."""
        # Get current sort order
        current_sort = self.tree.heading(col, 'text')[-1]
        
        # Toggle sort order
        if current_sort == '↓':
            reverse = False
            sort_char = '↑'
        else:
            reverse = True
            sort_char = '↓'
        
        # Clear previous sort indicators
        for c in self.tree['columns']:
            self.tree.heading(c, text=self.tree.heading(c)['text'].rstrip(' ↑↓'))
        
        # Set new sort indicator
        self.tree.heading(col, text=f"{self.tree.heading(col)['text']} {sort_char}")
        
        # Get all items and sort them
        items = [(self.tree.set(item, col), item) for item in self.tree.get_children('')]
        
        if is_numeric:
            # For numeric columns, convert to float for proper sorting
            try:
                items.sort(key=lambda x: float(x[0]) if x[0] else 0, reverse=reverse)
            except ValueError:
                items.sort(key=lambda x: x[0], reverse=reverse)
        else:
            items.sort(key=lambda x: x[0].lower() if x[0] else '', reverse=reverse)
        
        # Rearrange items in sorted positions
        for index, (val, item) in enumerate(items):
            self.tree.move(item, '', index)
        
        # Make sure the selected item is still visible
        if self.tree.selection():
            self.tree.see(self.tree.selection()[0])
    
    def _load_attendance(self):
        """Load attendance data for the selected date."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get all students
        students = self.manager.list_students()
        
        # Get attendance for the selected date
        attendance = self.manager.get_attendance_for_date(self.selected_date)
        
        # Create a mapping of student_id to status
        status_map = {a['student_id']: a['status'] for a in attendance}
        
        # Add students to the treeview
        for student in students:
            roll = student['roll']
            status = self.attendance_data.get(roll, 'Absent')
            item = self.tree.insert('', 'end', values=(roll, student['name'], status, "Edit"))
            self._update_row_style(item, status)
        
        # Update status bar
        total = len(self.attendance_data)
        present = sum(1 for s in self.attendance_data.values() if s == 'Present')
        self.status_var.set(f"Total: {total} | Present: {present} | Absent: {total - present}")
    
    def _on_search(self, *args):
        """Handle search box changes."""
        search_term = self.search_var.get().lower()
        
        # Show all items if search is empty
        if not search_term:
            for item in self.tree.get_children():
                self.tree.item(item, tags=('visible',))
                self.tree.detach(item)
                self.tree.attach(item, '', 'end')
            return
        
        # Filter items based on search term
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            
            # Check if search term matches roll or name
            if (search_term in values[0].lower() or 
                search_term in values[1].lower()):
                self.tree.item(item, tags=('visible',))
                self.tree.detach(item)
                self.tree.attach(item, '', 'end')
            else:
                self.tree.detach(item)
    
    def _on_item_double_click(self, event):
        """Handle double-click on a student to toggle status."""
        region = self.tree.identify_region(event.x, event.y)
        if region != 'cell':
            return
            
        column = self.tree.identify_column(event.x)
        item = self.tree.identify_row(event.y)
        
        if item and column == '#4':  # Action column
            self._edit_attendance(item)
        elif item:  # Any other column
            self._toggle_status(item)
    
    def _on_space_press(self, event):
        """Handle space key press to toggle status of selected item."""
        selected = self.tree.selection()
        if not selected:
            return
            
        self._toggle_status(selected[0])
        
        # Prevent default behavior (page scrolling)
        return 'break'
    
    def _toggle_status(self, item):
        """Toggle the status of a student."""
        values = list(self.tree.item(item, 'values'))
        current_status = values[2]
        new_status = 'Absent' if current_status == 'Present' else 'Present'
        
        # Update the treeview
        values[2] = new_status
        self.tree.item(item, values=values)
        
        # Update the attendance data
        roll = values[0]
        self.attendance_data[roll] = new_status
        
        # Update the row's appearance
        self._update_row_style(item, new_status)
        
    def _edit_attendance(self, item):
        """Edit the attendance status of a student."""
        values = self.tree.item(item, 'values')
        roll, name, status = values[:3]
        
        # Create a dialog to edit the status
        edit_dialog = tk.Toplevel(self)
        edit_dialog.title(f"Edit Attendance - {name}")
        edit_dialog.transient(self)
        edit_dialog.grab_set()
        
        # Center the dialog
        edit_dialog.geometry("300x150")
        x = self.winfo_x() + (self.winfo_width() - 300) // 2
        y = self.winfo_y() + (self.winfo_height() - 150) // 2
        edit_dialog.geometry(f"+{x}+{y}")
        
        # Status selection
        ttk.Label(edit_dialog, text=f"Select status for {name}:", padding=10).pack()
        
        status_var = tk.StringVar(value=status)
        status_frame = ttk.Frame(edit_dialog)
        status_frame.pack(pady=5)
        
        ttk.Radiobutton(status_frame, text="Present", variable=status_var, value="Present").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(status_frame, text="Absent", variable=status_var, value="Absent").pack(side=tk.LEFT, padx=10)
        
        # Buttons
        btn_frame = ttk.Frame(edit_dialog)
        btn_frame.pack(pady=10)
        
        def save_changes():
            new_status = status_var.get()
            if new_status != status:
                # Update the treeview
                new_values = list(values)
                new_values[2] = new_status
                self.tree.item(item, values=new_values)
                
                # Update the attendance data
                self.attendance_data[roll] = new_status
                
                # Update the row's appearance
                self._update_row_style(item, new_status)
                
                # Save the changes
                self._save_attendance()
            
            edit_dialog.destroy()
        
        ttk.Button(btn_frame, text="Save", command=save_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=edit_dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def _update_row_style(self, item, status):
        """Update the style of a row based on the attendance status."""
        if status == 'Present':
            self.tree.item(item, tags=('present',))
        else:
            self.tree.item(item, tags=('absent',))
    
    def _mark_all_present(self):
        """Mark all students as present."""
        for item in self.tree.get_children():
            student_id = self.tree.item(item, 'tags')[0]
            self.attendance_data[student_id] = 'P'
            self.tree.set(item, 'status', 'P')
        
        # Update status bar
        total = len(self.attendance_data)
        self.status_var.set(f"Total: {total} | Present: {total} | Absent: 0")
    
    def _mark_all_absent(self):
        """Mark all students as absent."""
        for item in self.tree.get_children():
            student_id = self.tree.item(item, 'tags')[0]
            self.attendance_data[student_id] = 'A'
            self.tree.set(item, 'status', 'A')
        
        # Update status bar
        total = len(self.attendance_data)
        self.status_var.set(f"Total: {total} | Present: 0 | Absent: {total}")
    
    def _save_attendance(self):
        """Save attendance data to the database."""
        try:
            # Save each student's attendance
            for student_id, status in self.attendance_data.items():
                self.manager.mark_attendance(
                    student_id=student_id,
                    date_obj=self.selected_date,
                    present=(status == 'P')
                )
            
            messagebox.showinfo(
                "Success",
                f"Attendance marked successfully for {self.selected_date}.",
                parent=self
            )
            
            # Refresh the data
            self._load_attendance()
            
        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Failed to save attendance: {str(e)}",
                parent=self
            )
    
    def _previous_date(self):
        """Navigate to the previous date."""
        self.selected_date -= timedelta(days=1)
        self._update_date_display()
    
    def _next_date(self):
        """Navigate to the next date."""
        # Don't allow future dates
        if self.selected_date >= date.today():
            return
            
        self.selected_date += timedelta(days=1)
        self._update_date_display()
    
    def _update_date_display(self):
        """Update the UI to reflect the current date."""
        self.date_label.config(text=self.selected_date.strftime("%A, %B %d, %Y"))
        self.title(f"Mark Attendance - {self.selected_date}")
        
        # Reload attendance for the new date
        self._load_attendance()


if __name__ == "__main__":
    # For testing
    root = tk.Tk()
    manager = AttendanceManager()
    
    # Add some sample data if needed
    if not manager.list_students():
        manager.add_student("1001", "John Doe", "Computer Science", 3)
        manager.add_student("1002", "Jane Smith", "Mathematics", 2)
        manager.add_student("1003", "Bob Johnson", "Physics", 4)
    
    app = AttendanceDialog(root, manager)
    root.mainloop()
