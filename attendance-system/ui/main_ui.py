import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime, date, timedelta
from typing import Optional, Dict, Any, List
import os
import json
from pathlib import Path

# Import the manager
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.attendance_manager import AttendanceManager

class AddStudentDialog(tk.Toplevel):
    """Dialog for adding a new student."""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Add New Student")
        self.parent = parent
        self.result = None
        
        self._setup_ui()
        
        # Make the dialog modal
        self.transient(parent)
        self.grab_set()
        self.wait_window(self)
    
    def _setup_ui(self):
        """Set up the user interface."""
        self.geometry("400x300")
        self.resizable(False, False)
        
        # Configure grid
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=3)
        
        # Form fields
        ttk.Label(self, text="Roll Number:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.roll_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.roll_var).grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        
        ttk.Label(self, text="Full Name:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        self.name_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.name_var).grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        
        ttk.Label(self, text="Department:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        self.dept_var = tk.StringVar()
        ttk.Entry(self, textvariable=self.dept_var).grid(row=2, column=1, padx=5, pady=5, sticky=tk.EW)
        
        ttk.Label(self, text="Year:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.W)
        self.year_var = tk.StringVar()
        year_combo = ttk.Combobox(
            self, 
            textvariable=self.year_var,
            values=["", "1", "2", "3", "4", "5", "6"],
            state="readonly"
        )
        year_combo.grid(row=3, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Add", command=self._on_add).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.LEFT, padx=5)
        
        # Center the window
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
        # Bind Enter key to add button
        self.bind('<Return>', lambda e: self._on_add())
        
    def _on_add(self):
        """Handle the Add button click."""
        roll = self.roll_var.get().strip()
        name = self.name_var.get().strip()
        dept = self.dept_var.get().strip()
        year = self.year_var.get().strip()
        
        if not roll or not name:
            messagebox.showerror("Error", "Roll number and name are required.", parent=self)
            return
            
        try:
            year_int = int(year) if year else None
            self.result = {
                'roll': roll,
                'name': name,
                'dept': dept if dept else None,
                'year': year_int
            }
            self.destroy()
        except ValueError:
            messagebox.showerror("Error", "Year must be a number.", parent=self)


class EditStudentDialog(AddStudentDialog):
    """Dialog for editing an existing student."""
    
    def __init__(self, parent, student_data: Dict[str, Any]):
        self.student_data = student_data
        super().__init__(parent)
        self.title("Edit Student")
        
    def _setup_ui(self):
        super()._setup_ui()
        
        # Pre-fill the form with student data
        self.roll_var.set(self.student_data.get('roll', ''))
        self.name_var.set(self.student_data.get('name', ''))
        self.dept_var.set(self.student_data.get('dept', ''))
        if 'year' in self.student_data and self.student_data['year'] is not None:
            self.year_var.set(str(self.student_data['year']))


class AttendanceSystemUI(tk.Tk):
    """Main application window for the Attendance System."""
    
    def __init__(self, manager: AttendanceManager):
        super().__init__()
        
        self.manager = manager
        self.title("Student Attendance Management System")
        self.geometry("1000x600")
        self.minsize(800, 500)
        
        # Configure styles
        self._setup_styles()
        
        # Create UI
        self._create_widgets()
        
        # Load initial data
        self._refresh_students_list()
        
        # Center the window
        self._center_window()
    
    def _setup_styles(self):
        """Configure ttk styles."""
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'))
        style.configure("TButton", padding=5)
        style.configure("Header.TFrame", background="#f0f0f0")
    
    def _create_widgets(self):
        """Create and arrange all UI widgets."""
        # Main container
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = ttk.Frame(main_frame, style="Header.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(
            header_frame, 
            text="Student Attendance Management System", 
            font=('Helvetica', 16, 'bold')
        ).pack(side=tk.LEFT, padx=10, pady=10)
        
        # Toolbar
        toolbar_frame = ttk.Frame(main_frame)
        toolbar_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(
            toolbar_frame, 
            text="Add Student", 
            command=self._on_add_student
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar_frame, 
            text="Edit Student", 
            command=self._on_edit_student
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar_frame, 
            text="Delete Student", 
            command=self._on_delete_student
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        ttk.Button(
            toolbar_frame, 
            text="Mark Attendance", 
            command=self._on_mark_attendance
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)
        
        ttk.Button(
            toolbar_frame, 
            text="Import Students", 
            command=self._on_import_students
        ).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(
            toolbar_frame, 
            text="Export Report", 
            command=self._on_export_report
        ).pack(side=tk.LEFT, padx=2)
        
        # Search frame
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._on_search)
        
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=(0, 5))
        
        # Students treeview with scrollbars
        tree_frame = ttk.Frame(main_frame)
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
            columns=('roll', 'name', 'dept', 'year', 'last_attendance', 'attendance_percent'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )
        
        # Configure the scrollbars
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        # Define columns
        self.tree.heading('roll', text='Roll Number', command=lambda: self._sort_column('roll', False))
        self.tree.heading('name', text='Name', command=lambda: self._sort_column('name', False))
        self.tree.heading('dept', text='Department', command=lambda: self._sort_column('dept', False))
        self.tree.heading('year', text='Year', command=lambda: self._sort_column('year', False))
        self.tree.heading('last_attendance', text='Last Attendance', command=lambda: self._sort_column('last_attendance', True))
        self.tree.heading('attendance_percent', text='Attendance %', command=lambda: self._sort_column('attendance_percent', True))
        
        # Set column widths
        self.tree.column('roll', width=100, anchor=tk.W)
        self.tree.column('name', width=200, anchor=tk.W)
        self.tree.column('dept', width=150, anchor=tk.W)
        self.tree.column('year', width=60, anchor=tk.CENTER)
        self.tree.column('last_attendance', width=120, anchor=tk.CENTER)
        self.tree.column('attendance_percent', width=100, anchor=tk.CENTER)
        
        # Pack the treeview
        self.tree.pack(fill=tk.BOTH, expand=True)
        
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
        
        # Bind double click to edit
        self.tree.bind("<Double-1>", lambda e: self._on_edit_student())
        self.tree.bind("<Return>", lambda e: self._on_edit_student())
        
        # Bind delete key to delete
        self.tree.bind("<Delete>", lambda e: self._on_delete_student())
        
        # Bind F5 to refresh
        self.bind("<F5>", lambda e: self._refresh_students_list())
    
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
        self.tree.see(self.tree.selection()[0] if self.tree.selection() else '')
    
    def _refresh_students_list(self, search_term: str = ''):
        """Refresh the list of students in the treeview."""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get all students
        students = self.manager.list_students()
        
        # Apply search filter if provided
        if search_term:
            search_term = search_term.lower()
            students = [
                s for s in students 
                if (search_term in s['roll'].lower() or 
                    search_term in s['name'].lower() or 
                    (s['dept'] and search_term in s['dept'].lower()))
            ]
        
        # Add students to the treeview
        for student in students:
            # Get attendance summary for the last 30 days
            end_date = date.today()
            start_date = end_date - timedelta(days=30)
            
            # Get attendance percentage
            attendance = self.manager.get_attendance_percentage(
                student['student_id'],
                start_date,
                end_date
            )
            
            # Get last attendance date
            last_attendance = self.manager.get_student_attendance(
                student['student_id'],
                start_date=date(2000, 1, 1),  # A date in the distant past
                end_date=end_date
            )
            
            last_date = last_attendance[-1]['date'] if last_attendance else "Never"
            
            self.tree.insert('', 'end', values=(
                student['roll'],
                student['name'],
                student.get('dept', ''),
                student.get('year', ''),
                last_date,
                f"{attendance:.1f}%" if attendance is not None else "N/A"
            ), tags=(student['student_id'],))
        
        # Update status bar
        count = len(students)
        self.status_var.set(f"{count} student{'s' if count != 1 else ''} found")
    
    def _on_search(self, *args):
        """Handle search box changes."""
        search_term = self.search_var.get()
        self._refresh_students_list(search_term)
    
    def _on_add_student(self):
        """Handle Add Student button click."""
        dialog = AddStudentDialog(self)
        if dialog.result:
            try:
                student_id = self.manager.add_student(
                    roll=dialog.result['roll'],
                    name=dialog.result['name'],
                    dept=dialog.result['dept'],
                    year=dialog.result['year']
                )
                self.status_var.set(f"Added student: {dialog.result['name']} (ID: {student_id})")
                self._refresh_students_list()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add student: {str(e)}", parent=self)
    
    def _on_edit_student(self, event=None):
        """Handle Edit Student button click or double-click."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student to edit.", parent=self)
            return
        
        # Get student ID from the selected item
        item = self.tree.item(selected[0])
        student_id = item['tags'][0]
        
        # Get student data
        student = self.manager.get_student(student_id)
        if not student:
            messagebox.showerror("Error", "Selected student not found.", parent=self)
            return
        
        # Show edit dialog
        dialog = EditStudentDialog(self, student)
        if dialog.result:
            try:
                success = self.manager.update_student(
                    student_id=student_id,
                    roll=dialog.result['roll'],
                    name=dialog.result['name'],
                    dept=dialog.result['dept'],
                    year=dialog.result['year']
                )
                if success:
                    self.status_var.set(f"Updated student: {dialog.result['name']}")
                    self._refresh_students_list()
                else:
                    messagebox.showerror("Error", "Failed to update student.", parent=self)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to update student: {str(e)}", parent=self)
    
    def _on_delete_student(self, event=None):
        """Handle Delete Student button click or Delete key press."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student to delete.", parent=self)
            return
        
        # Get student details for confirmation
        item = self.tree.item(selected[0])
        student_name = item['values'][1]  # Name is the second column
        
        # Confirm deletion
        if not messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{student_name}'?\nThis action cannot be undone.",
            parent=self
        ):
            return
        
        # Get student ID from the selected item
        student_id = item['tags'][0]
        
        try:
            success = self.manager.delete_student(student_id)
            if success:
                self.status_var.set(f"Deleted student: {student_name}")
                self._refresh_students_list()
            else:
                messagebox.showerror("Error", "Failed to delete student.", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete student: {str(e)}", parent=self)
    
    def _on_mark_attendance(self):
        """Handle Mark Attendance button click."""
        # Check if any student exists
        if not self.manager.list_students():
            messagebox.showinfo("No Students", "Please add students before marking attendance.", parent=self)
            return
        
        # Show a calendar dialog to select date
        from tkcalendar import Calendar, DateEntry
        
        dialog = tk.Toplevel(self)
        dialog.title("Select Date")
        dialog.transient(self)
        dialog.grab_set()
        
        cal = Calendar(dialog, selectmode='day', date_pattern='y-mm-dd')
        cal.pack(padx=10, pady=10)
        
        def on_ok():
            selected_date = cal.get_date()
            dialog.destroy()
            self._show_attendance_dialog(selected_date)
        
        btn_frame = ttk.Frame(dialog)
        btn_frame.pack(pady=(0, 10))
        
        ttk.Button(btn_frame, text="OK", command=on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Center the dialog
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        dialog.wait_window()
    
    def _show_attendance_dialog(self, date_str: str):
        """Show the attendance marking dialog for the selected date."""
        try:
            # Convert string date to date object
            from datetime import datetime
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            today = date.today()
            
            # Don't allow future dates
            if selected_date > today:
                messagebox.showerror(
                    "Invalid Date",
                    "Cannot mark attendance for future dates.",
                    parent=self
                )
                return
                
            # Create a dialog for marking attendance
            dialog = tk.Toplevel(self)
            dialog.title(f"Mark Attendance - {selected_date}")
            dialog.geometry("800x600")
            dialog.minsize(600, 400)
            
            # Get attendance data for the selected date
            attendance_data = self.manager.get_attendance_for_date(selected_date)
            
            # Create a frame for the treeview
            tree_frame = ttk.Frame(dialog)
            tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Create a treeview to display attendance
            columns = ('roll', 'name', 'status')
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', selectmode='browse')
            
            # Define columns
            tree.heading('roll', text='Roll Number')
            tree.heading('name', text='Name')
            tree.heading('status', text='Status')
            
            # Set column widths
            tree.column('roll', width=120, anchor=tk.W)
            tree.column('name', width=300, anchor=tk.W)
            tree.column('status', width=100, anchor=tk.CENTER)
            
            # Add scrollbars
            vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
            hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
            tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
            
            # Grid layout
            tree.grid(row=0, column=0, sticky='nsew')
            vsb.grid(row=0, column=1, sticky='ns')
            hsb.grid(row=1, column=0, sticky='ew')
            
            # Configure grid weights
            tree_frame.grid_rowconfigure(0, weight=1)
            tree_frame.grid_columnconfigure(0, weight=1)
            
            # Get all students first
            all_students = self.manager.list_students()
            
            # Create a mapping of student_id to attendance status
            attendance_map = {str(a['student_id']): a['status'] for a in attendance_data}
            
            # Initialize attendance variables for all students
            self._attendance_vars = {}
            
            for student in all_students:
                student_id = str(student['student_id'])
                # Use existing status if available, otherwise default to 'A' (Absent)
                status = attendance_map.get(student_id, 'A')
                status_var = tk.StringVar(value=status)
                self._attendance_vars[student_id] = status_var
                
                tree.insert('', 'end', 
                    values=(
                        student['roll'],
                        student['name'],
                        status
                    ),
                    tags=(student_id,)
                )
            
            # Function to toggle status on click
            def on_click(event):
                item = tree.identify_row(event.y)
                if not item:
                    return
                    
                student_id = tree.item(item, 'tags')[0]
                if student_id not in self._attendance_vars:
                    # Initialize if not exists (shouldn't happen with our new code)
                    self._attendance_vars[student_id] = tk.StringVar(value='A')
                    
                current = self._attendance_vars[student_id].get()
                new_status = 'P' if current == 'A' else 'A'
                self._attendance_vars[student_id].set(new_status)
                tree.set(item, 'status', new_status)
            
            # Bind click event
            tree.bind('<Button-1>', on_click)
            
            # Add buttons
            btn_frame = ttk.Frame(dialog)
            btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
            
            def mark_all_present():
                for var in self._attendance_vars.values():
                    var.set('P')
                for item in tree.get_children():
                    tree.set(item, 'status', 'P')
            
            def mark_all_absent():
                for var in self._attendance_vars.values():
                    var.set('A')
                for item in tree.get_children():
                    tree.set(item, 'status', 'A')
            
            def save_attendance():
                try:
                    for student_id, var in self._attendance_vars.items():
                        self.manager.mark_attendance(
                            student_id=student_id,
                            date_obj=selected_date,
                            present=(var.get() == 'P')
                        )
                    
                    messagebox.showinfo(
                        "Success",
                        f"Attendance marked successfully for {selected_date}.",
                        parent=dialog
                    )
                    dialog.destroy()
                    
                except Exception as e:
                    messagebox.showerror(
                        "Error",
                        f"Failed to save attendance: {str(e)}",
                        parent=dialog
                    )
            
            ttk.Button(btn_frame, text="Mark All Present", command=mark_all_present).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Mark All Absent", command=mark_all_absent).pack(side=tk.LEFT, padx=5)
            ttk.Button(btn_frame, text="Save", command=save_attendance).pack(side=tk.RIGHT, padx=5)
            ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
            
            # Center the dialog
            dialog.update_idletasks()
            width = dialog.winfo_width()
            height = dialog.winfo_height()
            x = (dialog.winfo_screenwidth() // 2) - (width // 2)
            y = (dialog.winfo_screenheight() // 2) - (height // 2)
            dialog.geometry(f'{width}x{height}+{x}+{y}')
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load attendance data: {str(e)}", parent=self)
    
    def _on_import_students(self):
        """Handle Import Students button click."""
        file_path = filedialog.askopenfilename(
            title="Select File to Import",
            filetypes=[
                ("CSV Files", "*.csv"),
                ("JSON Files", "*.json"),
                ("All Files", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        try:
            success, errors = self.manager.import_students(file_path)
            
            if success > 0 or errors > 0:
                message = f"Import completed.\n\n"
                message += f"Successfully imported: {success} student{'s' if success != 1 else ''}\n"
                message += f"Failed to import: {errors} student{'s' if errors != 1 else ''}"
                
                if errors > 0:
                    messagebox.showwarning("Import Results", message, parent=self)
                else:
                    messagebox.showinfo("Import Successful", message, parent=self)
                
                # Refresh the student list
                self._refresh_students_list()
            else:
                messagebox.showinfo("No Data", "No valid student data found in the file.", parent=self)
                
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to import students: {str(e)}", parent=self)
    
    def _on_export_report(self):
        """Handle Export Report button click."""
        # Create a dialog to select date range and format
        dialog = tk.Toplevel(self)
        dialog.title("Export Attendance Report")
        dialog.transient(self)
        dialog.grab_set()
        
        # Date range selection
        ttk.Label(dialog, text="Start Date:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        start_date = DateEntry(dialog, width=12, background='darkblue',
                             foreground='white', borderwidth=2, date_pattern='y-mm-dd')
        start_date.grid(row=0, column=1, padx=5, pady=5, sticky=tk.W)
        
        ttk.Label(dialog, text="End Date:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        end_date = DateEntry(dialog, width=12, background='darkblue',
                           foreground='white', borderwidth=2, date_pattern='y-mm-dd')
        end_date.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Format selection
        ttk.Label(dialog, text="Format:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.W)
        format_var = tk.StringVar(value='csv')
        ttk.Radiobutton(dialog, text="CSV", variable=format_var, value='csv').grid(row=2, column=1, padx=5, pady=2, sticky=tk.W)
        ttk.Radiobutton(dialog, text="JSON", variable=format_var, value='json').grid(row=3, column=1, padx=5, pady=2, sticky=tk.W)
        
        # Buttons
        btn_frame = ttk.Frame(dialog)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        def on_export():
            try:
                # Get selected dates
                start = datetime.strptime(start_date.get(), '%Y-%m-%d').date()
                end = datetime.strptime(end_date.get(), '%Y-%m-%d').date()
                
                if start > end:
                    messagebox.showerror("Invalid Date Range", "Start date cannot be after end date.", parent=dialog)
                    return
                
                # Ask for save location
                file_ext = f".{format_var.get().lower()}"
                default_name = f"attendance_report_{start}_{end}{file_ext}"
                
                file_path = filedialog.asksaveasfilename(
                    defaultextension=file_ext,
                    initialfile=default_name,
                    filetypes=[
                        (f"{format_var.get().upper()} files", f"*{file_ext}"),
                        ("All files", "*.*")
                    ]
                )
                
                if not file_path:
                    return
                
                # Export the report
                output_path = self.manager.export_attendance_report(
                    start_date=start,
                    end_date=end,
                    output_format=format_var.get(),
                    output_file=file_path
                )
                
                messagebox.showinfo(
                    "Export Successful",
                    f"Report exported successfully to:\n{output_path}",
                    parent=dialog
                )
                
                dialog.destroy()
                
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export report: {str(e)}", parent=dialog)
        
        ttk.Button(btn_frame, text="Export", command=on_export).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        # Center the dialog
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        dialog.wait_window()


def main():
    """Main entry point for the application."""
    try:
        # Initialize the attendance manager
        manager = AttendanceManager()
        
        # Create and run the main application window
        app = AttendanceSystemUI(manager)
        app.mainloop()
        
    except Exception as e:
        messagebox.showerror("Fatal Error", f"The application encountered an error and needs to close.\n\nError: {str(e)}")
        raise
    finally:
        # Make sure the database connection is closed
        if 'manager' in locals():
            manager.close()


if __name__ == "__main__":
    main()
