"""
Fix rooms table - add missing columns
"""

import sqlite3
import os

def fix_rooms_table():
    db_path = 'timetable.db'
    
    if not os.path.exists(db_path):
        print("Database not found. Please run the app first to create database.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check existing columns in rooms table
    cursor.execute("PRAGMA table_info(rooms)")
    columns = [col[1] for col in cursor.fetchall()]
    
    print(f"Current columns in rooms table: {columns}")
    
    # Add room_type column if it doesn't exist
    if 'room_type' not in columns:
        print("Adding 'room_type' column...")
        cursor.execute("ALTER TABLE rooms ADD COLUMN room_type VARCHAR(50) DEFAULT 'Classroom'")
        print("✅ room_type column added")
    else:
        print("✅ room_type column already exists")
    
    # Add facilities column if it doesn't exist
    if 'facilities' not in columns:
        print("Adding 'facilities' column...")
        cursor.execute("ALTER TABLE rooms ADD COLUMN facilities TEXT DEFAULT ''")
        print("✅ facilities column added")
    else:
        print("✅ facilities column already exists")
    
    conn.commit()
    
    # Verify
    cursor.execute("SELECT id, room_number, room_type, facilities FROM rooms")
    rooms = cursor.fetchall()
    print(f"\n✅ Rooms table now has {len(rooms)} rooms")
    for room in rooms:
        print(f"   {room[1]} | Type: {room[2]} | Facilities: {room[3]}")
    
    conn.close()
    print("\n✅ Migration complete! Restart your app.")

if __name__ == '__main__':
    fix_rooms_table()