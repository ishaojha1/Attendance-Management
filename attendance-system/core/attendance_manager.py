from datetime import date, datetime, timedelta
from typing import List, Dict, Optional, Tuple, Any, Union
import os
import json
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('attendance_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Add the parent directory to the path to allow relative imports
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.database_handler import DatabaseHandler

class AttendanceManager:
    """
    Core class for managing student attendance.
    Handles all business logic and acts as an interface between the UI and database.
    """
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the AttendanceManager with a database connection.
        
        Args:
            db_path: Optional path to the SQLite database file.
                     If not provided, uses a default location.
        """
        self.db = DatabaseHandler(db_path)
        logger.info("Initialized AttendanceManager")
    
    # Student Management
    def add_student(self, roll: str, name: str, dept: str = "", year: Optional[int] = None) -> int:
        """
        Add a new student to the system.
        
        Args:
            roll: Student's roll number (must be unique)
            name: Student's full name
            dept: Department (optional)
            year: Year of study (optional)
            
        Returns:
            int: The student_id of the newly created student
            
        Raises:
            ValueError: If roll or name is empty
            sqlite3.IntegrityError: If a student with the same roll number already exists
        """
        if not roll or not name:
            raise ValueError("Roll number and name are required")
            
        logger.info(f"Adding new student: {name} (Roll: {roll})")
        return self.db.add_student(roll, name, dept, year)
    
    def get_student(self, student_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a student by ID.
        
        Args:
            student_id: The ID of the student to retrieve
            
        Returns:
            Dict containing student details or None if not found
        """
        return self.db.get_student_by_id(student_id)
    
    def get_student_by_roll(self, roll: str) -> Optional[Dict[str, Any]]:
        """
        Get a student by roll number.
        
        Args:
            roll: The roll number to search for
            
        Returns:
            Dict containing student details or None if not found
        """
        return self.db.get_student_by_roll(roll)
    
    def list_students(self) -> List[Dict[str, Any]]:
        """
        Get a list of all students.
        
        Returns:
            List of student dictionaries
        """
        return self.db.get_all_students()
    
    def update_student(
        self, 
        student_id: int, 
        roll: Optional[str] = None, 
        name: Optional[str] = None,
        dept: Optional[str] = None,
        year: Optional[int] = None
    ) -> bool:
        """
        Update student information.
        
        Args:
            student_id: ID of the student to update
            roll: New roll number (optional)
            name: New name (optional)
            dept: New department (optional)
            year: New year (optional)
            
        Returns:
            bool: True if update was successful, False otherwise
        """
        updates = {}
        if roll is not None:
            updates['roll'] = roll.strip()
        if name is not None:
            updates['name'] = name.strip()
        if dept is not None:
            updates['dept'] = dept.strip() if dept else None
        if year is not None:
            updates['year'] = year
            
        if not updates:
            return False
            
        logger.info(f"Updating student ID {student_id} with: {updates}")
        return self.db.update_student(student_id, **updates)
    
    def delete_student(self, student_id: int) -> bool:
        """
        Delete a student and all their attendance records.
        
        Args:
            student_id: ID of the student to delete
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        logger.info(f"Deleting student with ID: {student_id}")
        return self.db.delete_student(student_id)
    
    # Attendance Management
    def mark_attendance(
        self, 
        student_id: int, 
        date_obj: Optional[date] = None, 
        present: bool = True
    ) -> bool:
        """
        Mark attendance for a student.
        
        Args:
            student_id: ID of the student
            date_obj: Date of attendance (defaults to today)
            present: Whether the student was present (True) or absent (False)
            
        Returns:
            bool: True if the operation was successful, False otherwise
        """
        if date_obj is None:
            date_obj = date.today()
            
        date_str = date_obj.isoformat()
        status = 'P' if present else 'A'
        
        logger.info(f"Marking student {student_id} as {'present' if present else 'absent'} on {date_str}")
        return self.db.mark_attendance(student_id, date_str, status)
    
    def get_attendance_for_date(self, date_obj: date) -> List[Dict[str, Any]]:
        """
        Get attendance records for a specific date.
        
        Args:
            date_obj: Date to get attendance for
            
        Returns:
            List of attendance records with student details
        """
        date_str = date_obj.isoformat()
        return self.db.get_attendance_for_date(date_str)
    
    def get_attendance_records(
        self, 
        start_date: date, 
        end_date: Optional[date] = None
    ) -> List[Dict[str, Any]]:
        """
        Get attendance records for a date range.
        
        Args:
            start_date: Start date of the range
            end_date: End date of the range (inclusive). If None, uses start_date.
            
        Returns:
            List of attendance records with student details
        """
        if end_date is None:
            end_date = start_date
            
        start_str = start_date.isoformat()
        end_str = end_date.isoformat()
        
        return self.db.get_attendance_records(start_str, end_str)
    
    def get_attendance_summary(
        self, 
        start_date: date, 
        end_date: Optional[date] = None
    ) -> List[Dict[str, Any]]:
        """
        Get attendance summary for all students in a date range.
        
        Args:
            start_date: Start date of the range
            end_date: End date of the range (inclusive). If None, uses start_date.
            
        Returns:
            List of attendance summaries with student details and statistics
        """
        if end_date is None:
            end_date = start_date
            
        start_str = start_date.isoformat()
        end_str = end_date.isoformat()
        
        return self.db.get_attendance_summary(start_str, end_str)
    
    def get_student_attendance(
        self, 
        student_id: int, 
        start_date: date, 
        end_date: Optional[date] = None
    ) -> List[Dict[str, Any]]:
        """
        Get attendance records for a specific student in a date range.
        
        Args:
            student_id: ID of the student
            start_date: Start date of the range
            end_date: End date of the range (inclusive). If None, uses start_date.
            
        Returns:
            List of attendance records for the student
        """
        if end_date is None:
            end_date = start_date
            
        start_str = start_date.isoformat()
        end_str = end_date.isoformat()
        
        with self.db.conn:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                SELECT date, status
                FROM attendance
                WHERE student_id = ? AND date BETWEEN ? AND ?
                ORDER BY date
                """,
                (student_id, start_str, end_str)
            )
            return [dict(row) for row in cursor.fetchall()]
    
    def get_attendance_percentage(
        self, 
        student_id: int, 
        start_date: date, 
        end_date: Optional[date] = None
    ) -> float:
        """
        Calculate attendance percentage for a student in a date range.
        
        Args:
            student_id: ID of the student
            start_date: Start date of the range
            end_date: End date of the range (inclusive). If None, uses start_date.
            
        Returns:
            float: Attendance percentage (0-100)
        """
        if end_date is None:
            end_date = start_date
            
        # Get all dates in the range
        delta = end_date - start_date
        total_days = delta.days + 1  # +1 to include both start and end dates
        
        if total_days <= 0:
            return 0.0
            
        # Get present days
        records = self.get_student_attendance(student_id, start_date, end_date)
        present_days = sum(1 for r in records if r['status'] == 'P')
        
        # Calculate percentage
        percentage = (present_days / total_days) * 100
        return round(percentage, 2)
    
    # Data Import/Export
    def export_attendance_report(
        self, 
        start_date: date, 
        end_date: Optional[date] = None,
        output_format: str = 'csv',
        output_file: Optional[str] = None
    ) -> str:
        """
        Export attendance report to a file.
        
        Args:
            start_date: Start date of the report
            end_date: End date of the report (inclusive). If None, uses start_date.
            output_format: Output format ('csv' or 'json')
            output_file: Path to the output file. If None, generates a default name.
            
        Returns:
            str: Path to the generated report file
        """
        if end_date is None:
            end_date = start_date
            
        # Generate default filename if not provided
        if output_file is None:
            date_str = start_date.strftime('%Y%m%d')
            if start_date != end_date:
                date_str += f'_{end_date.strftime("%Y%m%d")}'
            output_file = f'attendance_report_{date_str}.{output_format}'
            
        # Get attendance data
        summary = self.get_attendance_summary(start_date, end_date)
        
        # Write to file
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        if output_format.lower() == 'json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'start_date': start_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'generated_at': datetime.now().isoformat(),
                    'students': summary
                }, f, indent=2)
        else:  # Default to CSV
            import csv
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                if not summary:
                    return str(output_path)
                    
                # Write header
                fieldnames = ['roll', 'name', 'dept', 'year', 'days_in_range', 'present', 'absent', 'percentage']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                # Write data
                for record in summary:
                    writer.writerow({
                        'roll': record['roll'],
                        'name': record['name'],
                        'dept': record.get('dept', ''),
                        'year': record.get('year', ''),
                        'days_in_range': record['days_in_range'],
                        'present': record['present'],
                        'absent': record['absent'],
                        'percentage': f"{record['percentage']:.2f}%"
                    })
        
        logger.info(f"Exported attendance report to {output_path}")
        return str(output_path)
    
    def import_students(self, file_path: str) -> Tuple[int, int]:
        """
        Import students from a JSON or CSV file.
        
        Args:
            file_path: Path to the input file
            
        Returns:
            Tuple[int, int]: (success_count, error_count)
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
            
        success = 0
        errors = 0
        
        try:
            if file_path.suffix.lower() == '.json':
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    students = data.get('students', [])
            else:  # Assume CSV
                import csv
                with open(file_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    students = list(reader)
            
            for student in students:
                try:
                    # Normalize field names
                    roll = student.get('roll') or student.get('Roll') or student.get('ROLL') or ''
                    name = student.get('name') or student.get('Name') or student.get('NAME') or ''
                    dept = student.get('dept') or student.get('Dept') or student.get('DEPT') or ''
                    year = student.get('year') or student.get('Year') or student.get('YEAR')
                    
                    # Convert year to int if it's a string
                    if isinstance(year, str) and year.strip():
                        try:
                            year = int(year)
                        except (ValueError, TypeError):
                            year = None
                    
                    # Add student
                    self.add_student(
                        roll=roll.strip(),
                        name=name.strip(),
                        dept=dept.strip(),
                        year=year
                    )
                    success += 1
                except Exception as e:
                    logger.error(f"Error importing student {student}: {e}")
                    errors += 1
                    
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            raise
            
        return success, errors
    
    def close(self) -> None:
        """Close the database connection."""
        self.db.close()
        logger.info("Closed database connection")
    
    def __del__(self):
        """Ensure the database connection is closed when the object is destroyed."""
        self.close()
