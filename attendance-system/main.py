#!/usr/bin/env python3
"""
Student Attendance Management System (SAMS)

A desktop application for managing student attendance with a user-friendly interface.
"""
import os
import sys
import json
from datetime import datetime, date, timedelta
from pathlib import Path
import logging

# Add the parent directory to the path to allow relative imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.attendance_manager import AttendanceManager
from ui.main_ui import AttendanceSystemUI

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('attendance_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def load_sample_data(manager: AttendanceManager):
    """Load sample data if the database is empty."""
    try:
        # Check if we already have students
        if manager.list_students():
            return
        
        logger.info("Loading sample data...")
        
        # Create sample data directory if it doesn't exist
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        
        sample_file = data_dir / "sample_students.json"
        
        # Create sample data if it doesn't exist
        if not sample_file.exists():
            sample_data = {
                "students": [
                    {"roll": "1001", "name": "John Doe", "dept": "Computer Science", "year": 3},
                    {"roll": "1002", "name": "Jane Smith", "dept": "Mathematics", "year": 2},
                    {"roll": "1003", "name": "Bob Johnson", "dept": "Physics", "year": 4},
                    {"roll": "1004", "name": "Alice Brown", "dept": "Chemistry", "year": 1},
                    {"roll": "1005", "name": "Charlie Wilson", "dept": "Biology", "year": 2}
                ]
            }
            
            with open(sample_file, 'w') as f:
                json.dump(sample_data, f, indent=2)
        
        # Import the sample data
        success, errors = manager.import_students(str(sample_file))
        logger.info(f"Imported {success} sample students. Errors: {errors}")
        
        # Add some sample attendance data for the past 30 days
        students = manager.list_students()
        today = date.today()
        
        for i in range(30):
            current_date = today - timedelta(days=i)
            
            for student in students:
                # Randomly mark attendance (70% chance of being present)
                import random
                present = random.random() < 0.7
                
                manager.mark_attendance(
                    student_id=student['student_id'],
                    date_obj=current_date,
                    present=present
                )
        
        logger.info("Added sample attendance data")
        
    except Exception as e:
        logger.error(f"Error loading sample data: {str(e)}")

def main():
    """Main entry point for the application."""
    try:
        logger.info("Starting Student Attendance Management System")
        
        # Initialize the attendance manager
        manager = AttendanceManager()
        
        # Load sample data if the database is empty
        load_sample_data(manager)
        
        # Create and run the main application window
        app = AttendanceSystemUI(manager)
        app.mainloop()
        
    except Exception as e:
        logger.critical(f"Fatal error: {str(e)}", exc_info=True)
        
        # Show error message if possible
        try:
            import tkinter.messagebox as messagebox
            messagebox.showerror(
                "Fatal Error",
                "The application encountered an error and needs to close.\n\n"
                f"Error: {str(e)}\n\n"
                "Please check the log file for more details."
            )
        except Exception:
            pass
            
        sys.exit(1)
        
    finally:
        # Make sure the database connection is closed
        if 'manager' in locals():
            manager.close()
        
        logger.info("Application terminated")

if __name__ == "__main__":
    main()
