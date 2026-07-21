from app import app, db
from models import Teacher, Department

with app.app_context():
    print("=" * 50)
    print("TESTING DATA PERSISTENCE")
    print("=" * 50)
    
    # Check current data
    depts = Department.query.all()
    teachers = Teacher.query.all()
    
    print(f"Current departments: {len(depts)}")
    for d in depts:
        print(f"  - {d.code}: {d.name}")
    
    print(f"Current teachers: {len(teachers)}")
    for t in teachers:
        print(f"  - {t.name}")
    
    # ADD A TEST TEACHER
    if len(teachers) == 0:
        print("\n📝 Adding a test teacher...")
        test_teacher = Teacher(name="TEST TEACHER - DO NOT DELETE", email="test@test.com", max_hours_per_day=5)
        db.session.add(test_teacher)
        db.session.commit()
        print("✅ Test teacher added!")
    else:
        print(f"\n✅ Test teacher already exists: {teachers[0].name}")
    
    # Check again
    teachers = Teacher.query.all()
    print(f"\nTeachers after operation: {len(teachers)}")
    for t in teachers:
        print(f"  - {t.name}")
    
    print("\n" + "=" * 50)
    print("Now STOP the server (Ctrl+C) and run this script again")
    print("The test teacher should STILL be there!")
    print("=" * 50)