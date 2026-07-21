"""
Add sample courses with same names for different sections
"""

from app import app, db
from models import Department, Teacher, Section, Course

with app.app_context():
    # Get departments
    cse = Department.query.filter_by(code='CSE').first()
    aiml = Department.query.filter_by(code='AIML').first()
    
    if not cse:
        print("Please add departments first!")
        exit()
    
    # Get teachers
    teacher1 = Teacher.query.first()
    if not teacher1:
        print("Please add teachers first!")
        exit()
    
    # Get sections
    section_a = Section.query.filter_by(name='CSE-A').first()
    section_b = Section.query.filter_by(name='CSE-B').first()
    
    if not section_a or not section_b:
        print("Please add sections first!")
        exit()
    
    # Add MATHS for Section A
    course_a = Course(
        code='MATHS101',
        name='Mathematics',
        credits=3,
        duration_hours=2,
        department_id=cse.id,
        teacher_id=teacher1.id,
        section_id=section_a.id
    )
    
    # Add MATHS for Section B (SAME code and name!)
    course_b = Course(
        code='MATHS101',
        name='Mathematics',
        credits=3,
        duration_hours=2,
        department_id=cse.id,
        teacher_id=teacher1.id,
        section_id=section_b.id
    )
    
    db.session.add(course_a)
    db.session.add(course_b)
    db.session.commit()
    
    print("✅ Added MATHS for both CSE-A and CSE-B sections!")
    print("\n📚 Courses in database:")
    
    courses = Course.query.all()
    for course in courses:
        print(f"   {course.code} - {course.name} (Section: {course.section.name})")