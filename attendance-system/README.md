# Student Attendance Management System (SAMS)

A desktop application for managing student attendance with a user-friendly interface, built with Python and Tkinter.

## Features

- **Student Management**
  - Add, edit, and delete student records
  - View student details including roll number, name, department, and year
  - Import/export student data in CSV or JSON format

- **Attendance Tracking**
  - Mark attendance for individual students or entire classes
  - View attendance history and statistics
  - Generate attendance reports for specific date ranges
  - Calculate attendance percentages

- **User Interface**
  - Modern, intuitive interface
  - Search and filter functionality
  - Sortable columns
  - Keyboard shortcuts for common actions

- **Data Management**
  - SQLite database for reliable data storage
  - Automatic backup of data
  - Sample data generation for testing

## Prerequisites

- Python 3.7 or higher
- Required Python packages (install using `pip install -r requirements.txt`):
  - tkcalendar
  - pillow (for better UI components)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/student-attendance-system.git
   cd student-attendance-system
   ```

2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```

2. The main window will open with the following options:
   - **Add Student**: Add a new student to the system
   - **Edit Student**: Modify existing student information
   - **Delete Student**: Remove a student from the system
   - **Mark Attendance**: Record attendance for a specific date
   - **Import/Export**: Import student data or export attendance reports

## Keyboard Shortcuts

- **F5**: Refresh the student list
- **Ctrl+S**: Save changes
- **Delete**: Delete selected student
- **Enter**: Edit selected student
- **Escape**: Close dialogs
- **Space**: Toggle attendance status in the attendance dialog

## File Structure

```
attendance-system/
├── core/                    # Core application logic
│   └── attendance_manager.py  # Main attendance management class
├── db/                      # Database related code
│   └── database_handler.py   # Database operations
├── ui/                      # User interface components
│   ├── __init__.py
│   ├── main_ui.py           # Main application window
│   └── attendance_ui.py     # Attendance marking dialog
├── data/                    # Data files and exports
│   └── sample_students.json  # Sample student data
├── main.py                  # Application entry point
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Database Schema

The application uses SQLite with the following tables:

### Students
- `student_id` (INTEGER, PRIMARY KEY)
- `roll` (TEXT, UNIQUE)
- `name` (TEXT)
- `dept` (TEXT, optional)
- `year` (INTEGER, optional)
- `created_at` (TIMESTAMP)
- `updated_at` (TIMESTAMP)

### Attendance
- `record_id` (INTEGER, PRIMARY KEY)
- `student_id` (INTEGER, FOREIGN KEY)
- `date` (TEXT)
- `status` (TEXT, 'P' for present, 'A' for absent)
- `created_at` (TIMESTAMP)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For support, please open an issue in the GitHub repository.

---

**Note**: This is a desktop application and requires a graphical interface to run.
