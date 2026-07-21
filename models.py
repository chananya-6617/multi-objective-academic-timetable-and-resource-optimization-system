from flask_sqlalchemy import SQLAlchemy
import json

db = SQLAlchemy()

class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)

class Teacher(db.Model):
    __tablename__ = 'teachers'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'))
    designation = db.Column(db.String(50))
    phone = db.Column(db.String(20))
    max_hours_per_day = db.Column(db.Integer, default=8)
    availability = db.Column(db.Text, default='{}')
    
    department = db.relationship('Department', backref='teachers')
    
    def get_availability(self):
        if self.availability:
            return json.loads(self.availability)
        return {}
    
    def set_availability(self, availability_dict):
        self.availability = json.dumps(availability_dict)

class Room(db.Model):
    __tablename__ = 'rooms'
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(100))
    capacity = db.Column(db.Integer, nullable=False)
    room_type = db.Column(db.String(50), default='Classroom')
    facilities = db.Column(db.String(200), default='')

class Section(db.Model):
    __tablename__ = 'sections'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)
    semester = db.Column(db.Integer)
    student_count = db.Column(db.Integer, default=30)
    
    department = db.relationship('Department', backref='sections')

class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    credits = db.Column(db.Integer, default=3)
    duration_hours = db.Column(db.Integer, default=1)
    department_id = db.Column(db.Integer, db.ForeignKey('departments.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id', ondelete="CASCADE"), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id'), nullable=False)
    
    department = db.relationship('Department', backref='courses')
    teacher = db.relationship('Teacher', backref='courses')
    section = db.relationship('Section', backref='courses')

class TimeSlot(db.Model):
    __tablename__ = 'time_slots'
    id = db.Column(db.Integer, primary_key=True)
    day = db.Column(db.String(20), nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    is_break = db.Column(db.Boolean, default=False)
    break_name = db.Column(db.String(50))

class TimetableEntry(db.Model):
    __tablename__ = 'timetable_entries'
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id', ondelete="CASCADE"), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('teachers.id', ondelete="CASCADE"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id', ondelete="CASCADE"), nullable=False)
    section_id = db.Column(db.Integer, db.ForeignKey('sections.id', ondelete="CASCADE"), nullable=False)
    time_slot_id = db.Column(db.Integer, db.ForeignKey('time_slots.id'), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    
    course = db.relationship('Course', backref='timetable_entries', lazy='joined')
    teacher = db.relationship('Teacher', backref='timetable_entries', lazy='joined')
    room = db.relationship('Room', backref='timetable_entries', lazy='joined')
    section = db.relationship('Section', backref='timetable_entries', lazy='joined')
    time_slot = db.relationship('TimeSlot', backref='timetable_entries', lazy='joined')