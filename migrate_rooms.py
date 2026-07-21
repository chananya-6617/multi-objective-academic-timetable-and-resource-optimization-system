"""
Add room_type column to existing rooms table
"""

import sqlite3
import os

def migrate_rooms():
    db_path = 'timetable.db'
    
    if not os.path.exists(db_path):
        print("Database not found. Please run the app first.")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if room_type column exists
    cursor.execute("PRAGMA table_info(rooms)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'room_type' not in columns:
        print("Adding room_type column to rooms table...")
        cursor.execute("ALTER TABLE rooms ADD COLUMN room_type VARCHAR(50)")
        print("✅ room_type column added")
    else:
        print("✅ room_type column already exists")
    
    if 'facilities' not in columns:
        print("Adding facilities column to rooms table...")
        cursor.execute("ALTER TABLE rooms ADD COLUMN facilities TEXT")
        print("✅ facilities column added")
    else:
        print("✅ facilities column already exists")
    
    # Update existing rooms with default values if they are NULL
    cursor.execute("UPDATE rooms SET room_type = 'Classroom' WHERE room_type IS NULL")
    cursor.execute("UPDATE rooms SET facilities = '' WHERE facilities IS NULL")
    
    conn.commit()
    
    # Verify
    cursor.execute("SELECT id, room_number, room_type, facilities FROM rooms")
    rooms = cursor.fetchall()
    
    print("\n📋 Current Rooms:")
    for room in rooms:
        print(f"   {room[1]} | Type: {room[2] or 'NULL'} | Facilities: {room[3] or 'NULL'}")
    
    conn.close()
    print("\n✅ Migration complete! Restart your app.")

if __name__ == '__main__':
    migrate_rooms()