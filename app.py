from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from models import db, Department, Teacher, Room, Section, Course, TimeSlot, TimetableEntry
from prolog_validator import prolog_validator
import json
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///timetable.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
TIME_SLOTS = ['09:00', '10:00', '11:00', '12:00', '13:00', '14:00', '15:00', '16:00']
SEMESTERS = [1, 2]

def refresh_prolog_facts():
    if not prolog_validator.enabled:
        return
    try:
        prolog_validator.clear_facts()
        occupied_entries = TimetableEntry.query.all()
        occupied_list = []
        for entry in occupied_entries:
            teacher = Teacher.query.get(entry.teacher_id)
            time_slot = TimeSlot.query.get(entry.time_slot_id)
            if teacher and time_slot:
                occupied_list.append([teacher.name, time_slot.day, time_slot.start_time, entry.semester])
        if occupied_list:
            prolog_validator.load_occupied_slots(occupied_list)
        teachers = Teacher.query.all()
        availability_list = []
        for teacher in teachers:
            avail = teacher.get_availability()
            for day, times in avail.items():
                for time in times:
                    availability_list.append([teacher.name, day.capitalize(), time])
        if availability_list:
            prolog_validator.load_teacher_availability(availability_list)
        if prolog_validator.enabled:
            print(f"✅ Prolog facts refreshed: {len(occupied_list)} slots, {len(availability_list)} availabilities")
    except Exception as e:
        print(f"⚠️ Prolog refresh skipped: {e}")

def init_time_slots():
    if TimeSlot.query.count() == 0:
        for day in DAYS:
            for start in TIME_SLOTS:
                hour = int(start[:2])
                end_hour = hour + 1
                end = f"{end_hour:02d}:00"
                slot = TimeSlot(day=day, start_time=start, end_time=end, is_break=False)
                db.session.add(slot)
        
        breaks = [('Short Break', '10:50', '11:00'), ('Lunch Break', '13:00', '13:30')]
        for name, start, end in breaks:
            for day in DAYS:
                slot = TimeSlot(day=day, start_time=start, end_time=end, is_break=True, break_name=name)
                db.session.add(slot)
        db.session.commit()
        print("✅ Time slots initialized")

with app.app_context():
    db.create_all()
    init_time_slots()
    
    if Department.query.count() == 0:
        depts = [
            Department(code='CSE', name='Computer Science Engineering'),
            Department(code='AIML', name='Artificial Intelligence & Machine Learning'),
            Department(code='ECE', name='Electronics Engineering'),
            Department(code='IT', name='Information Technology'),
        ]
        for d in depts:
            db.session.add(d)
        db.session.commit()
        print("✅ Added default departments")
    
    refresh_prolog_facts()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/teachers', methods=['GET', 'POST'])
def manage_teachers():
    if request.method == 'POST':
        try:
            availability = {}
            for day in DAYS:
                slots = request.form.getlist(f'availability_{day}')
                if slots:
                    availability[day.lower()] = slots
            
            teacher = Teacher(
                name=request.form['name'],
                email=request.form.get('email', ''),
                department_id=int(request.form['department_id']) if request.form.get('department_id') else None,
                designation=request.form.get('designation', ''),
                phone=request.form.get('phone', ''),
                max_hours_per_day=int(request.form.get('max_hours', 8))
            )
            teacher.set_availability(availability)
            db.session.add(teacher)
            db.session.commit()
            refresh_prolog_facts()
            flash(f'Teacher "{teacher.name}" added!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('manage_teachers'))
    
    teachers = Teacher.query.all()
    departments = Department.query.all()
    return render_template('teachers.html', teachers=teachers, departments=departments, days=DAYS, time_slots=TIME_SLOTS)

@app.route('/teacher_availability/<int:teacher_id>')
def get_teacher_availability(teacher_id):
    teacher = Teacher.query.get_or_404(teacher_id)
    availability = teacher.get_availability()
    formatted = {}
    for day, slots in availability.items():
        formatted[day.capitalize()] = slots
    return jsonify(formatted)

@app.route('/get_slots_status')
def get_slots_status():
    try:
        teacher_id = request.args.get('teacher_id', type=int)
        section_id = request.args.get('section_id', type=int)
        semester = request.args.get('semester', 1, type=int)
        
        if not teacher_id or not section_id:
            return jsonify({'error': 'Missing teacher_id or section_id', 'success': False}), 400
        
        all_slots = []
        for day in DAYS:
            for time in TIME_SLOTS:
                all_slots.append({'day': day, 'time': time})
        
        section_occupied = {}
        section_entries = TimetableEntry.query.filter_by(section_id=section_id, semester=semester).all()
        for entry in section_entries:
            ts = TimeSlot.query.get(entry.time_slot_id)
            if ts:
                key = f"{ts.day}_{ts.start_time}"
                section_occupied[key] = True
        
        teacher_busy = {}
        teacher_entries = TimetableEntry.query.filter_by(teacher_id=teacher_id, semester=semester).all()
        for entry in teacher_entries:
            ts = TimeSlot.query.get(entry.time_slot_id)
            if ts:
                key = f"{ts.day}_{ts.start_time}"
                teacher_busy[key] = True
        
        teacher = Teacher.query.get(teacher_id)
        teacher_availability = teacher.get_availability() if teacher else {}
        
        slots = []
        for slot in all_slots:
            key = f"{slot['day']}_{slot['time']}"
            day_key = slot['day'].lower()
            
            if key in section_occupied:
                status = 'occupied'
                message = 'Already assigned to this section'
            elif key in teacher_busy:
                status = 'teacher_busy'
                message = 'Teacher busy at this time'
            elif day_key in teacher_availability and teacher_availability[day_key]:
                if slot['time'] in teacher_availability[day_key]:
                    status = 'available'
                    message = 'Available'
                else:
                    status = 'not_available'
                    message = 'Teacher not available'
            else:
                status = 'available'
                message = 'Available'
            
            slots.append({'day': slot['day'], 'time': slot['time'], 'status': status, 'message': message})
        
        return jsonify({'success': True, 'slots': slots})
    except Exception as e:
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/rooms', methods=['GET', 'POST'])
def manage_rooms():
    if request.method == 'POST':
        try:
            room = Room(
                room_number=request.form['room_number'],
                name=request.form.get('name', ''),
                capacity=int(request.form['capacity']),
                room_type=request.form.get('room_type', 'Classroom'),
                facilities=request.form.get('facilities', '')
            )
            db.session.add(room)
            db.session.commit()
            flash(f'Room "{room.room_number}" added successfully!', 'success')
        except Exception as e:
            print(f"Error: {e}")
            flash(f'Error: {str(e)}', 'danger')
            db.session.rollback()
        return redirect(url_for('manage_rooms'))
    
    rooms = Room.query.all()
    return render_template('rooms.html', rooms=rooms)

@app.route('/sections', methods=['GET', 'POST'])
def manage_sections():
    if request.method == 'POST':
        try:
            section = Section(
                name=request.form['name'],
                department_id=int(request.form['department_id']),
                semester=int(request.form.get('semester', 1)),
                student_count=int(request.form.get('student_count', 30))
            )
            db.session.add(section)
            db.session.commit()
            flash(f'Section "{section.name}" added!', 'success')
        except Exception as e:
            flash(f'Error: {str(e)}', 'danger')
        return redirect(url_for('manage_sections'))
    sections = Section.query.all()
    departments = Department.query.all()
    return render_template('sections.html', sections=sections, departments=departments)

@app.route('/courses', methods=['GET', 'POST'])
def manage_courses():
    if request.method == 'POST':
        try:
            selected_slots_json = request.form.get('selected_slots', '[]')
            selected_slots = json.loads(selected_slots_json) if selected_slots_json else []
            
            teacher_id = int(request.form['teacher_id'])
            teacher = Teacher.query.get(teacher_id)
            
            conflicts_found = []
            if teacher and prolog_validator.enabled:
                for slot in selected_slots:
                    day = slot['day']
                    time = slot['time']
                    if not prolog_validator.check_availability(teacher.name, day, time, 1):
                        conflicts_found.append(f"{day} {time}")
                        suggestion = prolog_validator.suggest_next_slot(teacher.name, day, time, 1)
                        if suggestion:
                            print(f"💡 Prolog suggestion for {teacher.name}: Try {suggestion} instead of {time}")
            
            if conflicts_found:
                print(f"⚠️ Prolog detected potential conflicts: {conflicts_found}")
            
            course = Course(
                code=request.form['code'],
                name=request.form['name'],
                credits=int(request.form.get('credits', 3)),
                duration_hours=int(request.form.get('duration', 1)),
                department_id=int(request.form['department_id']),
                teacher_id=teacher_id,
                section_id=int(request.form['section_id'])
            )
            db.session.add(course)
            db.session.flush()
            
            room_id = request.form.get('room_id')
            if not room_id or room_id == '':
                first_room = Room.query.first()
                room_id = first_room.id if first_room else None
            
            for slot in selected_slots:
                day = slot['day']
                time = slot['time']
                
                time_slot = TimeSlot.query.filter_by(day=day, start_time=time, is_break=False).first()
                if time_slot:
                    entry = TimetableEntry(
                        course_id=course.id,
                        teacher_id=course.teacher_id,
                        room_id=room_id,
                        section_id=course.section_id,
                        time_slot_id=time_slot.id,
                        semester=course.section.semester
                    )
                    db.session.add(entry)
            
            db.session.commit()
            refresh_prolog_facts()
            
            if conflicts_found:
                flash(f'Course "{course.code}" added but Prolog detected {len(conflicts_found)} potential conflicts.', 'warning')
            else:
                flash(f'Course "{course.code}" added with {len(selected_slots)} time slots!', 'success')
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            flash(f'Error: {str(e)}', 'danger')
            db.session.rollback()
        return redirect(url_for('manage_courses'))
    
    courses = Course.query.all()
    teachers = Teacher.query.all()
    sections = Section.query.all()
    departments = Department.query.all()
    rooms = Room.query.all()
    return render_template('courses.html', courses=courses, teachers=teachers, sections=sections, 
                          departments=departments, rooms=rooms)

@app.route('/generate', methods=['GET', 'POST'])
def generate_timetable():
    if request.method == 'POST':
        semester = int(request.form.get('semester', 1))
        
        sections = Section.query.filter_by(semester=semester).all()
        rooms = Room.query.all()
        time_slots = TimeSlot.query.filter_by(is_break=False).all()
        
        for section in sections:
            courses = Course.query.filter_by(section_id=section.id).all()
            
            for course in courses:
                existing_entries = TimetableEntry.query.filter_by(
                    course_id=course.id,
                    semester=semester
                ).all()
                
                if not existing_entries:
                    slots_needed = course.credits
                    assigned_count = 0
                    available_slots = time_slots.copy()
                    random.shuffle(available_slots)
                    
                    for time_slot in available_slots:
                        if assigned_count >= slots_needed:
                            break
                        
                        teacher = Teacher.query.get(course.teacher_id)
                        if teacher:
                            avail = teacher.get_availability()
                            day_key = time_slot.day.lower()
                            if day_key in avail and avail[day_key]:
                                if time_slot.start_time not in avail[day_key]:
                                    continue
                        
                        room = rooms[0] if rooms else None
                        if room:
                            existing = TimetableEntry.query.filter_by(
                                section_id=section.id,
                                time_slot_id=time_slot.id,
                                semester=semester
                            ).first()
                            
                            if not existing:
                                entry = TimetableEntry(
                                    course_id=course.id,
                                    teacher_id=course.teacher_id,
                                    room_id=room.id,
                                    section_id=section.id,
                                    time_slot_id=time_slot.id,
                                    semester=semester
                                )
                                db.session.add(entry)
                                assigned_count += 1
        
        db.session.commit()
        refresh_prolog_facts()
        
        flash(f'Timetable for Semester {semester} generated!', 'success')
        return redirect(url_for('view_timetable', semester=semester))
    
    return render_template('generate.html', semesters=SEMESTERS)

# ==================== FIXED VIEW TIMETABLE ROUTE - WITH ENTRY_ID ====================

@app.route('/view/timetable')
@app.route('/view/timetable/<int:semester>')
def view_timetable(semester=1):
    sections = Section.query.filter_by(semester=semester).all()
    
    section_timetables = {}
    
    for section in sections:
        entries = TimetableEntry.query.filter_by(section_id=section.id, semester=semester).all()
        
        grid = {}
        for day in DAYS:
            grid[day] = {}
            for ts in TIME_SLOTS:
                grid[day][ts] = None
        
        # Add lunch break
        for day in DAYS:
            grid[day]['13:00'] = {'type': 'break', 'name': 'Lunch Break'}
        
        for entry in entries:
            ts = TimeSlot.query.get(entry.time_slot_id)
            if ts:
                course = Course.query.get(entry.course_id)
                teacher = Teacher.query.get(entry.teacher_id)
                room = Room.query.get(entry.room_id)
                
                # CRITICAL: entry_id MUST be included for drag and drop to work
                grid[ts.day][ts.start_time] = {
                    'type': 'course',
                    'entry_id': entry.id,  # THIS IS CRITICAL - DON'T REMOVE
                    'course_code': course.code if course else 'N/A',
                    'course_name': course.name if course else 'N/A',
                    'teacher': teacher.name if teacher else 'N/A',
                    'room': room.room_number if room else 'N/A'
                }
        
        section_timetables[section.name] = grid
    
    return render_template('view_timetable.html', 
                          section_timetables=section_timetables,
                          days=DAYS,
                          time_slots=TIME_SLOTS,
                          semester=semester)

@app.route('/view/semester/<int:semester>')
def view_semester_timetable(semester):
    return redirect(url_for('view_timetable', semester=semester))

@app.route('/advanced_timetable')
def advanced_timetable():
    return redirect(url_for('view_timetable', semester=1))

# ==================== FIXED DRAG & DROP API ====================

@app.route('/api/update_timetable_slot', methods=['POST'])
def update_timetable_slot():
    try:
        data = request.get_json()
        print(f"📥 Received drag drop data: {data}")
        
        entry_id = data.get('entry_id')
        new_day = data.get('day')
        new_time = data.get('time_slot')
        semester = data.get('semester', 1)
        
        print(f"🔄 Drag & Drop: Moving entry {entry_id} to {new_day} {new_time}")
        
        if not entry_id:
            return jsonify({'success': False, 'message': 'Missing entry_id'}), 400
        
        entry = TimetableEntry.query.get(entry_id)
        if not entry:
            return jsonify({'success': False, 'message': f'Entry {entry_id} not found'}), 404
        
        # Find the new time slot
        new_time_slot = TimeSlot.query.filter_by(day=new_day, start_time=new_time, is_break=False).first()
        if not new_time_slot:
            return jsonify({'success': False, 'message': f'Invalid time slot: {new_day} {new_time}'}), 404
        
        # Check teacher conflict
        teacher_conflict = TimetableEntry.query.filter(
            TimetableEntry.teacher_id == entry.teacher_id,
            TimetableEntry.time_slot_id == new_time_slot.id,
            TimetableEntry.id != entry_id,
            TimetableEntry.semester == semester
        ).first()
        
        if teacher_conflict:
            teacher = Teacher.query.get(entry.teacher_id)
            return jsonify({'success': False, 'message': f'Teacher {teacher.name} is already scheduled at this time'}), 409
        
        # Check section conflict
        section_conflict = TimetableEntry.query.filter(
            TimetableEntry.section_id == entry.section_id,
            TimetableEntry.time_slot_id == new_time_slot.id,
            TimetableEntry.id != entry_id,
            TimetableEntry.semester == semester
        ).first()
        
        if section_conflict:
            section = Section.query.get(entry.section_id)
            return jsonify({'success': False, 'message': f'Section {section.name} already has a class at this time'}), 409
        
        # Update the entry
        entry.time_slot_id = new_time_slot.id
        db.session.commit()
        
        # Refresh Prolog facts
        refresh_prolog_facts()
        
        print(f"✅ Successfully moved entry {entry_id} to {new_day} {new_time}")
        return jsonify({'success': True, 'message': 'Schedule updated successfully'})
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/delete_entry/<int:entry_id>', methods=['DELETE'])
def delete_entry(entry_id):
    entry = TimetableEntry.query.get_or_404(entry_id)
    db.session.delete(entry)
    db.session.commit()
    refresh_prolog_facts()
    return jsonify({'success': True, 'message': 'Entry deleted'})

@app.route('/api/auto_schedule', methods=['POST'])
def auto_schedule():
    try:
        data = request.get_json()
        semester = data.get('semester', 1)
        
        sections = Section.query.filter_by(semester=semester).all()
        rooms = Room.query.all()
        time_slots = TimeSlot.query.filter_by(is_break=False).all()
        
        for section in sections:
            courses = Course.query.filter_by(section_id=section.id).all()
            
            for course in courses:
                existing_entries = TimetableEntry.query.filter_by(
                    course_id=course.id,
                    semester=semester
                ).first()
                
                if not existing_entries:
                    slots_needed = course.credits
                    assigned_count = 0
                    available_slots = time_slots.copy()
                    random.shuffle(available_slots)
                    
                    for time_slot in available_slots:
                        if assigned_count >= slots_needed:
                            break
                        
                        teacher = Teacher.query.get(course.teacher_id)
                        if teacher:
                            avail = teacher.get_availability()
                            day_key = time_slot.day.lower()
                            if day_key in avail and avail[day_key]:
                                if time_slot.start_time not in avail[day_key]:
                                    continue
                        
                        room = rooms[0] if rooms else None
                        if room:
                            existing = TimetableEntry.query.filter_by(
                                section_id=section.id,
                                time_slot_id=time_slot.id,
                                semester=semester
                            ).first()
                            
                            if not existing:
                                entry = TimetableEntry(
                                    course_id=course.id,
                                    teacher_id=course.teacher_id,
                                    room_id=room.id,
                                    section_id=section.id,
                                    time_slot_id=time_slot.id,
                                    semester=semester
                                )
                                db.session.add(entry)
                                assigned_count += 1
        
        db.session.commit()
        refresh_prolog_facts()
        
        return jsonify({'success': True, 'message': 'Auto schedule generated'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/delete/<entity>/<int:id>')
def delete_entity(entity, id):
    try:
        if entity == 'department':
            item = Department.query.get_or_404(id)
        elif entity == 'teacher':
            item = Teacher.query.get_or_404(id)
        elif entity == 'room':
            item = Room.query.get_or_404(id)
        elif entity == 'section':
            item = Section.query.get_or_404(id)
        elif entity == 'course':
            TimetableEntry.query.filter_by(course_id=id).delete()
            item = Course.query.get_or_404(id)
        else:
            flash('Invalid!', 'danger')
            return redirect(url_for('index'))
        db.session.delete(item)
        db.session.commit()
        refresh_prolog_facts()
        flash(f'{entity} deleted!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting: {str(e)}', 'danger')
    return redirect(request.referrer or url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)