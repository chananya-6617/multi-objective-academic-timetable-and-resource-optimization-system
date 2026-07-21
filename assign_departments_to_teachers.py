"""
Assign departments to existing teachers
"""

import sqlite3

# Connect to database
conn = sqlite3.connect('timetable.db')
cursor = conn.cursor()

# Check what departments we have
cursor.execute("SELECT id, code, name FROM departments")
departments = cursor.fetchall()
print("Departments in database:")
for dept in departments:
    print(f"  ID: {dept[0]} | {dept[1]} - {dept[2]}")

# Get CSE department ID (assuming first department is CSE)
if departments:
    dept_id = departments[0][0]  # This gets the ID of first department
    dept_code = departments[0][1]
    print(f"\n📌 Will assign teachers to: {dept_code} (ID: {dept_id})")
    
    # Update all teachers to this department
    cursor.execute("UPDATE teachers SET department_id = ?", (dept_id,))
    updated_count = cursor.rowcount
    
    conn.commit()
    
    print(f"✅ Updated {updated_count} teachers!")
    
    # Verify the update
    cursor.execute("""
        SELECT t.name, d.code 
        FROM teachers t 
        LEFT JOIN departments d ON t.department_id = d.id
    """)
    print("\nUpdated Teachers:")
    for teacher in cursor.fetchall():
        print(f"  {teacher[0]} -> Department: {teacher[1]}")
else:
    print("No departments found! Please restart app first.")

conn.close()
print("\n✅ DONE! Now refresh your teachers page.")