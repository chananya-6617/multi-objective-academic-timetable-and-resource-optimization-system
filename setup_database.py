"""
Complete database setup with departments
"""

from app import app, db
from models import Department, Teacher, Room, Section, Course, BreakTime

def setup_database():
    """Create all tables and add default data"""
    
    with app.app_context():
        # Drop all tables (clear everything)
        print("🗑️  Dropping all existing tables...")
        db.drop_all()
        
        # Create all tables fresh
        print("📝 Creating fresh tables...")
        db.create_all()
        
        # Add departments
        print("\n➕ Adding departments...")
        departments = [
            Department(code="CSE", name="Computer Science Engineering", building="Block A", head_of_department="Dr. John Smith"),
            Department(code="AIML", name="Artificial Intelligence & Machine Learning", building="Block B", head_of_department="Dr. Sarah Johnson"),
            Department(code="ECE", name="Electronics & Communication Engineering", building="Block C", head_of_department="Dr. Robert Brown"),
            Department(code="EEE", name="Electrical & Electronics Engineering", building="Block D", head_of_department="Dr. Emily Davis"),
            Department(code="ME", name="Mechanical Engineering", building="Block E", head_of_department="Dr. Michael Wilson"),
            Department(code="CE", name="Civil Engineering", building="Block F", head_of_department="Dr. Jessica Martinez"),
            Department(code="IT", name="Information Technology", building="Block G", head_of_department="Dr. David Lee"),
        ]
        
        for dept in departments:
            db.session.add(dept)
        
        db.session.commit()
        
        # Add default breaks
        print("\n☕ Adding default breaks...")
        breaks = [
            BreakTime(name="Short Break", start_time="10:30", end_time="10:40", duration_minutes=10, is_lunch=False),
            BreakTime(name="Lunch Break", start_time="13:00", end_time="13:40", duration_minutes=40, is_lunch=True),
            BreakTime(name="Short Break", start_time="15:30", end_time="15:40", duration_minutes=10, is_lunch=False),
        ]
        
        for break_time in breaks:
            db.session.add(break_time)
        
        db.session.commit()
        
        # Add sample rooms
        print("\n🏠 Adding sample rooms...")
        rooms = [
            Room(room_number="R101", name="Lecture Hall 1", capacity=50, room_type="Classroom", facilities="Projector, Whiteboard, AC"),
            Room(room_number="R102", name="Lecture Hall 2", capacity=40, room_type="Classroom", facilities="Projector, Whiteboard"),
            Room(room_number="L201", name="Computer Lab", capacity=30, room_type="Laboratory", facilities="Computers, Projector, Internet"),
        ]
        
        for room in rooms:
            db.session.add(room)
        
        db.session.commit()
        
        # Verify departments were added
        print("\n" + "=" * 50)
        print("✅ DATABASE SETUP COMPLETE!")
        print("=" * 50)
        
        # List all departments
        all_depts = Department.query.all()
        print(f"\n📋 Departments added ({len(all_depts)}):")
        for dept in all_depts:
            print(f"   ID: {dept.id} | {dept.code} - {dept.name}")
        
        print("\n☕ Breaks added:")
        breaks_list = BreakTime.query.all()
        for brk in breaks_list:
            print(f"   {brk.name}: {brk.start_time} - {brk.end_time} ({brk.duration_minutes} min)")
        
        print("\n🏠 Rooms added:")
        rooms_list = Room.query.all()
        for room in rooms_list:
            print(f"   {room.room_number}: {room.name} (Capacity: {room.capacity})")
        
        print("\n" + "=" * 50)
        print("🎉 Setup successful! You can now run the app.")
        print("=" * 50)

if __name__ == '__main__':
    setup_database()