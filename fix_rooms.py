# fix_rooms_schema.py
import sqlite3

def fix_rooms_table():
    conn = sqlite3.connect('timetable.db')
    cursor = conn.cursor()
    
    # Check existing columns
    cursor.execute("PRAGMA table_info(rooms)")
    columns = [col[1] for col in cursor.fetchall()]
    
    print(f"Existing columns: {columns}")
    
    # Add room_type column if missing
    if 'room_type' not in columns:
        cursor.execute("ALTER TABLE rooms ADD COLUMN room_type TEXT DEFAULT 'Classroom'")
        print("✅ Added room_type column")
    
    # Add facilities column if missing
    if 'facilities' not in columns:
        cursor.execute("ALTER TABLE rooms ADD COLUMN facilities TEXT DEFAULT ''")
        print("✅ Added facilities column")
    
    conn.commit()
    conn.close()
    print("✅ Database schema updated successfully!")

if __name__ == '__main__':
    fix_rooms_table()