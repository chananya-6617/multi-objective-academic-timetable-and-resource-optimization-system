"""
Verify database contents
"""

import sqlite3

conn = sqlite3.connect('timetable.db')
cursor = conn.cursor()

print("=" * 50)
print("DATABASE VERIFICATION")
print("=" * 50)

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print(f"\nTables found: {len(tables)}")
for table in tables:
    print(f"  - {table[0]}")

# Check departments
cursor.execute("SELECT COUNT(*) FROM departments")
count = cursor.fetchone()[0]
print(f"\nDepartments count: {count}")

if count > 0:
    cursor.execute("SELECT id, code, name FROM departments")
    print("\nDepartments:")
    for row in cursor.fetchall():
        print(f"  {row[0]}: {row[1]} - {row[2]}")
else:
    print("\n⚠️ NO DEPARTMENTS FOUND!")
    print("Run: python add_departments_fixed.py")

conn.close()