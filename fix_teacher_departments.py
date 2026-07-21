"""
Fix all teachers - assign them to departments
"""

from app import app, db
from models import Teacher, Department

with app.app_context():
    # Check current teachers
    teachers = Teacher.query.all()
    departments = Department.query.all()
    
    print("=" * 50)
    print("CURRENT STATUS")
    print("=" * 50)
    
    print(f"\nDepartments in database: {len(departments)}")
    for dept in departments:
        print(f"   ID: {dept.id} - {dept.code} - {dept.name}")
    
    print(f"\nTeachers in database: {len(teachers)}")
    for teacher in teachers:
        dept_name = teacher.department.name if teacher.department else "None"
        print(f"   ID: {teacher.id} - {teacher.name} - Department: {dept_name}")
    
    # If there are no departments, add them
    if len(departments) == 0:
        print("\n⚠️ No departments found! Adding default departments...")
        default_depts = [
            Department(code='CSE', name='Computer Science Engineering', building='Block A'),
            Department(code='AIML', name='Artificial Intelligence & Machine Learning', building='Block B'),
            Department(code='ECE', name='Electronics & Communication Engineering', building='Block C'),
            Department(code='IT', name='Information Technology', building='Block D'),
        ]
        for dept in default_depts:
            db.session.add(dept)
        db.session.commit()
        print("✅ Added 4 departments")
        departments = Department.query.all()
    
    # Get first department (CSE) for assigning
    if departments:
        default_dept = departments[0]
        print(f"\n📌 Using department: {default_dept.code} - {default_dept.name} (ID: {default_dept.id})")
        
        # Update all teachers to this department
        for teacher in teachers:
            teacher.department_id = default_dept.id
            print(f"   ✓ Updated {teacher.name} -> {default_dept.code}")
        
        db.session.commit()
    
    # Verify
    print("\n" + "=" * 50)
    print("UPDATED STATUS")
    print("=" * 50)
    
    teachers = Teacher.query.all()
    for teacher in teachers:
        dept_name = teacher.department.name if teacher.department else "None"
        dept_code = teacher.department.code if teacher.department else "None"
        print(f"   {teacher.name} - Department: {dept_code} ({dept_name})")
    
    print("\n✅ Done! Now restart your app and refresh the teachers page.")