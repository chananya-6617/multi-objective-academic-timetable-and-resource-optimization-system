import sqlite3
import os

print("=" * 50)
print("DATABASE SAVE TEST")
print("=" * 50)

# Check if database exists
if os.path.exists('timetable.db'):
    print("Database file EXISTS")
    size = os.path.getsize('timetable.db')
    print(f"File size: {size} bytes")
else:
    print("Database file DOES NOT EXIST")

# Try to save something
conn = sqlite3.connect('timetable.db')
cursor = conn.cursor()

# Create a test table
cursor.execute('CREATE TABLE IF NOT EXISTS test (id INTEGER, name TEXT)')
cursor.execute('INSERT INTO test VALUES (1, "TEST DATA")')
conn.commit()

print("\n✅ Saved test data to database")

# Verify it's saved
cursor.execute('SELECT * FROM test')
data = cursor.fetchall()
print(f"✅ Retrieved data: {data}")

conn.close()

print("\n" + "=" * 50)
print("NOW RUN THIS SCRIPT AGAIN")
print("The data should still be there!")
print("=" * 50)