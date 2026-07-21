"""
Complete Database Setup Script
This will create all tables and add sample data
"""

import sqlite3
import os

def create_database():
    """Create complete database with all tables"""
    
    db_path = 'timetable.db'
    
    # Delete old database if exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print("🗑️  Deleted old database")
    
    # Connect to create new database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("=" * 60)
    print("CREATING TIMETABLE DATABASE")
    print("=" * 60)
    
    # ============ CREATE TABLES ============
    print("\n📝 Creating tables...")
    
    # 1. Departments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS departments (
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
    print("   ✓ departments table created")
    
    # 2. Teachers table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS teachers (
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
    print("   ✓ teachers table created")
    
    # 3. Rooms table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number VARCHAR(20) NOT NULL,
            name VARCHAR(100),
            capacity INTEGER NOT NULL,
            room_type VARCHAR(50),
            facilities TEXT,
            building VARCHAR(50)
        )
    ''')
    print("   ✓ rooms table created")
    
    # 4. Sections table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(50) NOT NULL,
            department_id INTEGER NOT NULL,
            year INTEGER,
            semester INTEGER,
            student_count INTEGER DEFAULT 30,
            FOREIGN KEY (department_id) REFERENCES departments(id)
        )
    ''')
    print("   ✓ sections table created")
    
    # 5. Courses table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code VARCHAR(20) NOT NULL UNIQUE,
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
    print("   ✓ courses table created")
    
    # 6. Breaks table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS breaks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(50) NOT NULL,
            start_time VARCHAR(10) NOT NULL,
            end_time VARCHAR(10) NOT NULL,
            duration_minutes INTEGER NOT NULL,
            is_lunch BOOLEAN DEFAULT 0,
            applies_to_all_days BOOLEAN DEFAULT 1
        )
    ''')
    print("   ✓ breaks table created")
    
    # 7. Timetables table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS timetables (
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
    print("   ✓ timetables table created")
    
    # ============ ADD SAMPLE DATA ============
    print("\n📊 Adding sample data...")
    
    # Add departments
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
    
    # Add rooms
    rooms = [
        ("R101", "Lecture Hall 1", 50, "Classroom", "Projector, Whiteboard, AC", "Block A"),
        ("R102", "Lecture Hall 2", 40, "Classroom", "Projector, Whiteboard", "Block A"),
        ("L201", "Computer Lab", 30, "Laboratory", "Computers, Projector, Internet, AC", "Block B"),
        ("R103", "Smart Classroom", 35, "Classroom", "Smart Board, Projector, WiFi, AC", "Block C"),
    ]
    
    for room in rooms:
        cursor.execute('''
            INSERT INTO rooms (room_number, name, capacity, room_type, facilities, building)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', room)
    print(f"   ✓ Added {len(rooms)} rooms")
    
    # Add breaks
    breaks = [
        ("Short Break", "10:30", "10:40", 10, 0),
        ("Lunch Break", "13:00", "13:40", 40, 1),
        ("Short Break", "15:30", "15:40", 10, 0),
    ]
    
    for brk in breaks:
        cursor.execute('''
            INSERT INTO breaks (name, start_time, end_time, duration_minutes, is_lunch)
            VALUES (?, ?, ?, ?, ?)
        ''', brk)
    print(f"   ✓ Added {len(breaks)} breaks")
    
    # Add sample teachers
    teachers = [
        ("Dr. John Smith", "john@cse.edu", 1, "Professor", "Ph.D.", "Artificial Intelligence", "9876543210", 6),
        ("Dr. Sarah Johnson", "sarah@aiml.edu", 2, "Professor", "Ph.D.", "Machine Learning", "9876543211", 6),
        ("Dr. Robert Brown", "robert@ece.edu", 3, "Associate Professor", "M.Tech", "VLSI Design", "9876543212", 6),
        ("Dr. Emily Davis", "emily@cse.edu", 1, "Assistant Professor", "M.Tech", "Data Structures", "9876543213", 6),
        ("Prof. Michael Wilson", "michael@me.edu", 5, "Professor", "Ph.D.", "Thermal Engineering", "9876543214", 6),
    ]
    
    for teacher in teachers:
        cursor.execute('''
            INSERT INTO teachers (name, email, department_id, designation, qualification, specialization, phone, max_hours_per_day)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', teacher)
    print(f"   ✓ Added {len(teachers)} teachers")
    
    # Add sections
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
    
    # Add sample courses
    courses = [
        ("CS101", "Programming Fundamentals", 3, 2, 1, 1, 1),
        ("CS201", "Data Structures", 3, 2, 1, 4, 1),
        ("AIML101", "Introduction to AI", 3, 2, 2, 2, 3),
        ("ECE101", "Digital Electronics", 3, 2, 3, 3, 4),
        ("IT101", "Web Technologies", 3, 2, 7, 5, 5),
    ]
    
    for course in courses:
        cursor.execute('''
            INSERT INTO courses (code, name, credits, duration_hours, department_id, teacher_id, section_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', course)
    print(f"   ✓ Added {len(courses)} courses")
    
    # Commit all changes
    conn.commit()
    
    # ============ VERIFICATION ============
    print("\n" + "=" * 60)
    print("VERIFICATION")
    print("=" * 60)
    
    # Show departments
    cursor.execute("SELECT id, code, name FROM departments")
    depts = cursor.fetchall()
    print(f"\n📋 Departments ({len(depts)}):")
    for d in depts:
        print(f"   ID: {d[0]} | {d[1]} - {d[2]}")
    
    # Show teachers
    cursor.execute("SELECT id, name FROM teachers")
    teachers_list = cursor.fetchall()
    print(f"\n👨‍🏫 Teachers ({len(teachers_list)}):")
    for t in teachers_list:
        print(f"   ID: {t[0]} | {t[1]}")
    
    # Show sections
    cursor.execute("SELECT id, name FROM sections")
    sections_list = cursor.fetchall()
    print(f"\n📚 Sections ({len(sections_list)}):")
    for s in sections_list:
        print(f"   ID: {s[0]} | {s[1]}")
    
    # Show courses
    cursor.execute("SELECT id, code, name FROM courses")
    courses_list = cursor.fetchall()
    print(f"\n📖 Courses ({len(courses_list)}):")
    for c in courses_list:
        print(f"   ID: {c[0]} | {c[1]} - {c[2]}")
    
    # Show rooms
    cursor.execute("SELECT id, room_number, name FROM rooms")
    rooms_list = cursor.fetchall()
    print(f"\n🏠 Rooms ({len(rooms_list)}):")
    for r in rooms_list:
        print(f"   ID: {r[0]} | {r[1]} - {r[2]}")
    
    # Show breaks
    cursor.execute("SELECT id, name, start_time, end_time FROM breaks")
    breaks_list = cursor.fetchall()
    print(f"\n☕ Breaks ({len(breaks_list)}):")
    for b in breaks_list:
        print(f"   ID: {b[0]} | {b[1]}: {b[2]} - {b[3]}")
    
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ DATABASE SETUP COMPLETE!")
    print("=" * 60)
    print("\nNow run: python app.py")
    print("Then go to: http://localhost:5000/teachers")

if __name__ == '__main__':
    create_database(