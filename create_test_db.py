"""
Simple script to create and verify database
"""

import sqlite3
import os

# Delete any existing database
if os.path.exists('timetable.db'):
    os.remove('timetable.db')
    print("Deleted old database")

# Create new database
conn = sqlite3.connect('timetable.db')
cursor = conn.cursor()

# Create departments table
cursor.execute('''
    CREATE TABLE departments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT NOT NULL,
        name TEXT NOT NULL
    )
''')

# Insert departments
departments = [
    ('CSE', 'Computer Science Engineering'),
    ('AIML', 'Artificial Intelligence & Machine Learning'),
    ('ECE', 'Electronics & Communication Engineering'),
]

for code, name in departments:
    cursor.execute("INSERT INTO departments (code, name) VALUES (?, ?)", (code, name))

conn.commit()

# Verify
cursor.execute("SELECT * FROM departments")
print("\nDepartments in database:")
for row in cursor.fetchall():
    print(f"  ID: {row[0]}, Code: {row[1]}, Name: {row[2]}")

conn.close()
print(f"\n✅ Database created at: {os.path.abspath('timetable.db')}")