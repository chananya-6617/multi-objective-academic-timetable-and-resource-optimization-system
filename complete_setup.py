"""
Complete database setup with all tables and sample data
"""

import sqlite3
import os

def setup_complete_database():
    print("=" * 60)
    print("COMPLETE DATABASE SETUP")
    print("=" * 60)
    
    # Delete existing database
    if os.path.exists('timetable.db'):
        os.remove('timetable.db')
        print("✓ Deleted old database")
    
    # Create new database
    conn = sqlite3.connect('timetable.db')
    cursor = conn.cursor()
    
    print("\n📝 Creating tables...")
    
    # 1. Departments table
    cursor.execute('''
        CREATE TABLE departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code VARCHAR(20) NOT NULL UNIQUE,
            name VARCHAR(100) NOT NULL,
            description TEXT,
            building VARCHAR(50),
            head_of_department VARCHAR(100),
            phone VARCHAR(20),
            email VARCHAR(100),
            established_year INTEGER
        )
    ''')
    print("   ✓ departments table")
    
    # 2. Teachers table
    cursor.execute('''
        CREATE TABLE teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            department_id INTEGER,
            designation VARCHAR(50),
            qualification VARCHAR(200),
            specialization VARCHAR(200),
            phone VARCHAR(20),
            max_hours_per_day INTEGER DEFAULT 6,
            availability TEXT,
            FOREIGN KEY (department_id) REFERENCES departments(id)
        )
    ''')
    print("   ✓ teachers table")
    
    # 3. Rooms table
    cursor.execute('''
        CREATE TABLE rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number VARCHAR(20) NOT NULL,
            name VARCHAR(100),
            capacity INTEGER NOT NULL,
            room_type VARCHAR(50),
            facilities TEXT,
            building VARCHAR(50)
        )
    ''')
    print("   ✓ rooms table")
    
    # 4. Sections table
    cursor.execute('''
        CREATE TABLE sections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(50) NOT NULL,
            department_id INTEGER NOT NULL,
            year INTEGER,
            semester INTEGER,
            student_count INTEGER DEFAULT 30,
            FOREIGN KEY (department_id) REFERENCES departments(id)
        )
    ''')
    print("   ✓ sections table")
    
    # 5. Courses table
    cursor.execute('''
        CREATE TABLE courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code VARCHAR(20) NOT NULL,
            name VARCHAR(200) NOT NULL,
            credits INTEGER DEFAULT 3,
            duration_hours INTEGER DEFAULT 1,
            department_id INTEGER NOT NULL,
            teacher_id INTEGER NOT NULL,
            section_id INTEGER NOT NULL,
            FOREIGN KEY (department_id) REFERENCES departments(id),
            FOREIGN KEY (teacher_id) REFERENCES teachers(id),
            FOREIGN KEY (section_id) REFERENCES sections(id)
        )
    ''')
    print("   ✓ courses table")
    
    # 6. Breaks table
    cursor.execute('''
        CREATE TABLE breaks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(50) NOT NULL,
            start_time VARCHAR(10) NOT NULL,
            end_time VARCHAR(10) NOT NULL,
            duration_minutes INTEGER NOT NULL,
            is_lunch BOOLEAN DEFAULT 0,
            applies_to_all_days BOOLEAN DEFAULT 1
        )
    ''')
    print("   ✓ breaks table")
    
    # 7. Timetables table
    cursor.execute('''
        CREATE TABLE timetables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            room_id INTEGER NOT NULL,
            section_id INTEGER NOT NULL,
            day VARCHAR(20) NOT NULL,
            start_time VARCHAR(10) NOT NULL,
            end_time VARCHAR(10) NOT NULL,
            semester INTEGER NOT NULL,
            FOREIGN KEY (course_id) REFERENCES courses(id),
            FOREIGN KEY (room_id) REFERENCES rooms(id),
            FOREIGN KEY (section_id) REFERENCES sections(id)
        )
    ''')
    print("   ✓ timetables table")
    
    print("\n📊 Adding sample data...")
    
    # Add Departments
    departments = [
        ("CSE", "Computer Science Engineering", "Block A", "Dr. John Smith"),
        ("AIML", "Artificial Intelligence & Machine Learning", "Block B", "Dr. Sarah Johnson"),
        ("ECE", "Electronics & Communication Engineering", "Block C", "Dr. Robert Brown"),
        ("EEE", "Electrical & Electronics Engineering", "Block D", "Dr. Emily Davis"),
        ("ME", "Mechanical Engineering", "Block E", "Dr. Michael Wilson"),
        ("CE", "Civil Engineering", "Block F", "Dr. Jessica Martinez"),
        ("IT", "Information Technology", "Block G", "Dr. David Lee"),
    ]
    
    for dept in departments:
        cursor.execute('''
            INSERT INTO departments (code, name, building, head_of_department)
            VALUES (?, ?, ?, ?)
        ''', dept)
    print(f"   ✓ Added {len(departments)} departments")
    
    # Add Teachers
    teachers = [
        ("Dr. John Smith", "john@cse.edu", 1, "Professor", "Ph.D.", "AI", "9876543210", 6),
        ("Dr. Sarah Johnson", "sarah@aiml.edu", 2, "Professor", "Ph.D.", "ML", "9876543211", 6),
        ("Dr. Robert Brown", "robert@ece.edu", 3, "Professor", "Ph.D.", "VLSI", "9876543212", 6),
        ("Dr. Emily Davis", "emily@cse.edu", 1, "Associate Prof", "M.Tech", "DS", "9876543213", 6),
    ]
    
    for teacher in teachers:
        cursor.execute('''
            INSERT INTO teachers (name, email, department_id, designation, qualification, specialization, phone, max_hours_per_day)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', teacher)
    print(f"   ✓ Added {len(teachers)} teachers")
    
    # Add Rooms
    rooms = [
        ("R101", "Lecture Hall 1", 50, "Classroom", "Projector, Whiteboard", "Block A"),
        ("R102", "Lecture Hall 2", 40, "Classroom", "Projector, Whiteboard", "Block A"),
        ("L201", "Computer Lab", 30, "Laboratory", "Computers, Projector, Internet", "Block B"),
        ("R103", "Smart Classroom", 35, "Classroom", "Smart Board, Projector, WiFi", "Block C"),
    ]
    
    for room in rooms:
        cursor.execute('''
            INSERT INTO rooms (room_number, name, capacity, room_type, facilities, building)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', room)
    print(f"   ✓ Added {len(rooms)} rooms")
    
    # Add Sections
    sections = [
        ("CSE-A", 1, 1, 1, 35),
        ("CSE-B", 1, 1, 1, 32),
        ("AIML-A", 2, 1, 1, 30),
        ("ECE-A", 3, 1, 1, 35),
        ("IT-A", 7, 1, 1, 30),
    ]
    
    for section in sections:
        cursor.execute('''
            INSERT INTO sections (name, department_id, year, semester, student_count)
            VALUES (?, ?, ?, ?, ?)
        ''', section)
    print(f"   ✓ Added {len(sections)} sections")
    
    # Add Courses (with same code for different sections)
    courses = [
        ("MATHS101", "Mathematics", 3, 2, 1, 1, 1),  # CSE-A
        ("MATHS101", "Mathematics", 3, 2, 1, 1, 2),  # CSE-B (same code!)
        ("CS101", "Programming", 3, 2, 1, 1, 1),    # CSE-A
        ("CS101", "Programming", 3, 2, 1, 1, 2),    # CSE-B (same code!)
        ("AIML101", "AI Fundamentals", 3, 2, 2, 2, 3), # AIML-A
    ]
    
    for course in courses:
        cursor.execute('''
            INSERT INTO courses (code, name, credits, duration_hours, department_id, teacher_id, section_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', course)
    print(f"   ✓ Added {len(courses)} courses")
    
    # Add Breaks
    breaks = [
        ("Short Break", "10:30", "10:40", 10, 0),
        ("Lunch Break", "13:00", "13:40", 40, 1),
        ("Afternoon Break", "15:30", "15:40", 10, 0),
    ]
    
    for brk in breaks:
        cursor.execute('''
            INSERT INTO breaks (name, start_time, end_time, duration_minutes, is_lunch)
            VALUES (?, ?, ?, ?, ?)
        ''', brk)
    print(f"   ✓ Added {len(breaks)} breaks")
    
    conn.commit()
    
    # Verification
    print("\n" + "=" * 60)
    print("VERIFICATION")
    print("=" * 60)
    
    cursor.execute("SELECT COUNT(*) FROM departments")
    dept_count = cursor.fetchone()[0]
    print(f"\n📋 Departments: {dept_count}")
    
    cursor.execute("SELECT id, code, name FROM departments")
    for row in cursor.fetchall():
        print(f"   ID: {row[0]} | {row[1]} - {row[2]}")
    
    cursor.execute("SELECT COUNT(*) FROM teachers")
    teacher_count = cursor.fetchone()[0]
    print(f"\n👨‍🏫 Teachers: {teacher_count}")
    
    cursor.execute("SELECT COUNT(*) FROM sections")
    section_count = cursor.fetchone()[0]
    print(f"\n📚 Sections: {section_count}")
    
    cursor.execute("SELECT COUNT(*) FROM courses")
    course_count = cursor.fetchone()[0]
    print(f"\n📖 Courses: {course_count}")
    
    cursor.execute("SELECT code, name, section_id FROM courses")
    print("\n   Courses with same codes for different sections:")
    for row in cursor.fetchall():
        cursor.execute("SELECT name FROM sections WHERE id=?", (row[2],))
        section_name = cursor.fetchone()[0]
        print(f"   {row[0]} - {row[1]} (Section: {section_name})")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ DATABASE SETUP COMPLETE!")
    print("=" * 60)
    print("\nNow run: python app.py")
    print("Then go to: http://localhost:5000/teachers")

if __name__ == '__main__':
    setup_complete_database()