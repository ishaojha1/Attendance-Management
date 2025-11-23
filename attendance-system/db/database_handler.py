import sqlite3
from typing import List, Tuple, Optional, Dict, Any
import os

class DatabaseHandler:
    def __init__(self, db_path: str = None):
        """Initialize the database handler.
        
        Args:
            db_path: Path to the SQLite database file. If None, uses 'attendance.db' in the current directory.
        """
        if db_path is None:
            db_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
            os.makedirs(db_dir, exist_ok=True)
            db_path = os.path.join(db_dir, 'attendance.db')
            
        self.db_path = os.path.abspath(db_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        self._create_tables()

    def _create_tables(self) -> None:
        """Create necessary tables if they don't exist."""
        with self.conn:
            # Enable foreign key constraints
            self.conn.execute("PRAGMA foreign_keys = ON")
            
            # Students table
            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                dept TEXT,
                year INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )""")
            
            # Attendance table
            self.conn.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                status TEXT CHECK(status IN ('P','A')) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                UNIQUE(student_id, date)
            )""")
            
            # Create indexes for better performance
            self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_attendance_student_id 
            ON attendance(student_id)""")
            
            self.conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_attendance_date 
            ON attendance(date)""")

    # Student CRUD Operations
    def add_student(self, roll: str, name: str, dept: Optional[str] = None, year: Optional[int] = None) -> int:
        """Add a new student to the database.
        
        Args:
            roll: Student roll number (must be unique)
            name: Student name
            dept: Department (optional)
            year: Year of study (optional)
            
        Returns:
            int: The student_id of the newly created student
            
        Raises:
            sqlite3.IntegrityError: If a student with the same roll number already exists
        """
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute(
                """
                INSERT INTO students (roll, name, dept, year) 
                VALUES (?, ?, ?, ?)
                """,
                (roll.strip(), name.strip(), dept.strip() if dept else None, year)
            )
            return cursor.lastrowid

    def get_all_students(self) -> List[Dict[str, Any]]:
        """Retrieve all students from the database.
        
        Returns:
            List of student records as dictionaries
        """
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT student_id, roll, name, dept, year 
                FROM students 
                ORDER BY roll
                """)
            return [dict(row) for row in cursor.fetchall()]

    def get_student_by_roll(self, roll: str) -> Optional[Dict[str, Any]]:
        """Retrieve a student by their roll number.
        
        Args:
            roll: The roll number to search for
            
        Returns:
            Student record as a dictionary if found, None otherwise
        """
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute(
                """
                SELECT student_id, roll, name, dept, year 
                FROM students 
                WHERE roll = ?
                """,
                (roll,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_student(self, student_id: int, **kwargs) -> bool:
        """Update student information.
        
        Args:
            student_id: ID of the student to update
            **kwargs: Fields to update (roll, name, dept, year)
            
        Returns:
            bool: True if update was successful, False otherwise
        """
        if not kwargs:
            return False
            
        set_clause = ", ".join(f"{k} = ?" for k in kwargs)
        values = list(kwargs.values())
        values.append(student_id)
        
        try:
            with self.conn:
                self.conn.execute(
                    f"""
                    UPDATE students 
                    SET {set_clause}, updated_at = CURRENT_TIMESTAMP
                    WHERE student_id = ?
                    """,
                    values
                )
                return True
        except sqlite3.Error:
            return False

    def delete_student(self, student_id: int) -> bool:
        """Delete a student and their attendance records.
        
        Args:
            student_id: ID of the student to delete
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        try:
            with self.conn:
                self.conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
                return True
        except sqlite3.Error:
            return False

    # Attendance Operations
    def mark_attendance(self, student_id: int, date: str, status: str) -> bool:
        """Mark attendance for a student on a specific date.
        
        Args:
            student_id: ID of the student
            date: Date in 'YYYY-MM-DD' format
            status: 'P' for present, 'A' for absent
            
        Returns:
            bool: True if operation was successful
        """
        try:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO attendance (student_id, date, status)
                    VALUES (?, ?, ?)
                    ON CONFLICT(student_id, date) 
                    DO UPDATE SET status = excluded.status, created_at = CURRENT_TIMESTAMP
                    """,
                    (student_id, date, status.upper())
                )
                return True
        except sqlite3.Error:
            return False

    def get_attendance_for_date(self, date: str) -> List[Dict[str, Any]]:
        """Get attendance records for a specific date.
        
        Args:
            date: Date in 'YYYY-MM-DD' format
            
        Returns:
            List of attendance records with student details
        """
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT s.student_id, s.roll, s.name, 
                       COALESCE(a.status, 'A') as status
                FROM students s
                LEFT JOIN attendance a ON s.student_id = a.student_id AND a.date = ?
                ORDER BY s.roll
                """,
                (date,)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_attendance_records(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Get attendance records for a date range.
        
        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            
        Returns:
            List of attendance records with student details
        """
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT a.record_id, a.student_id, s.roll, s.name, 
                       a.date, a.status, a.created_at
                FROM attendance a
                JOIN students s ON a.student_id = s.student_id
                WHERE date BETWEEN ? AND ?
                ORDER BY a.date, s.roll
                """,
                (start_date, end_date)
            )
            return [dict(row) for row in cursor.fetchall()]

    def get_attendance_summary(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """Get attendance summary for all students in a date range.
        
        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            
        Returns:
            List of attendance summaries with student details and statistics
        """
        with self.conn:
            cursor = self.conn.cursor()
            
            # First, get total working days in the period
            cursor.execute("""
                SELECT COUNT(DISTINCT date) as total_days
                FROM attendance
                WHERE date BETWEEN ? AND ?
                """,
                (start_date, end_date)
            )
            result = cursor.fetchone()
            total_days = result['total_days'] if result and result['total_days'] > 0 else 1
            
            # Get attendance summary for each student
            cursor.execute("""
                SELECT 
                    s.student_id, 
                    s.roll, 
                    s.name,
                    s.dept,
                    s.year,
                    COUNT(a.record_id) as total_records,
                    SUM(CASE WHEN a.status = 'P' THEN 1 ELSE 0 END) as present_count
                FROM students s
                LEFT JOIN attendance a ON s.student_id = a.student_id 
                    AND a.date BETWEEN ? AND ?
                GROUP BY s.student_id
                ORDER BY s.roll
                """,
                (start_date, end_date)
            )
            
            summary = []
            for row in cursor.fetchall():
                row_dict = dict(row)
                present_count = row_dict.get('present_count', 0)
                total_records = row_dict.get('total_records', 0)
                
                # Calculate percentage, default to 0 if no records
                percentage = (present_count / total_days * 100) if total_days > 0 else 0
                
                summary.append({
                    'student_id': row_dict['student_id'],
                    'roll': row_dict['roll'],
                    'name': row_dict['name'],
                    'dept': row_dict['dept'],
                    'year': row_dict['year'],
                    'days_in_range': total_days,
                    'present': present_count,
                    'absent': total_days - present_count,
                    'percentage': round(percentage, 2)
                })
                
            return summary

    def close(self) -> None:
        """Close the database connection."""
        if self.conn:
            self.conn.close()

    def __del__(self):
        """Ensure the database connection is closed when the object is destroyed."""
        self.close()
