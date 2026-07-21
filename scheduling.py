# scheduling.py - Genetic Algorithm for Timetable Optimization

import random
import copy
from models import db, Teacher, Room, Section, Course, TimeSlot, TimetableEntry

class GeneticTimetableScheduler:
    """Genetic Algorithm for Timetable Optimization"""
    
    def __init__(self, semester, population_size=30, generations=50):
        self.semester = semester
        self.population_size = population_size
        self.generations = generations
        self.time_slots = []
        self.courses = []
        self.teachers = {}
        self.rooms = []
        self.sections = {}
        
    def initialize(self):
        """Load all data from database"""
        # Load non-break time slots
        self.time_slots = TimeSlot.query.filter_by(is_break=False).all()
        self.courses = Course.query.all()
        self.rooms = Room.query.all()
        
        # Load sections for this semester
        sections = Section.query.filter_by(semester=self.semester).all()
        self.sections = {s.id: s for s in sections}
        
        # Load teachers
        for teacher in Teacher.query.all():
            self.teachers[teacher.id] = teacher
    
    def get_available_slots(self, course, used_slots):
        """Get all valid time slots for a course"""
        available = []
        teacher = self.teachers.get(course.teacher_id)
        
        for slot in self.time_slots:
            # Check if section already has class at this slot
            if (course.section_id, slot.id) in used_slots:
                continue
            
            # Check teacher availability
            if teacher:
                avail = teacher.get_availability()
                day_key = slot.day.lower()
                if day_key in avail and avail[day_key]:
                    if slot.start_time not in avail[day_key]:
                        continue
            
            # Find suitable room
            for room in self.rooms:
                section = self.sections.get(course.section_id)
                if section and room.capacity >= section.student_count:
                    available.append((slot, room))
        
        return available
    
    def create_individual(self):
        """Create a random valid schedule"""
        schedule = {}
        used_slots = {}  # (section_id, slot_id) -> course_id
        
        for course in self.courses:
            if course.section_id not in self.sections:
                continue
                
            available = self.get_available_slots(course, used_slots)
            if available:
                slot, room = random.choice(available)
                schedule[course.id] = {
                    'course': course,
                    'teacher': self.teachers.get(course.teacher_id),
                    'room': room,
                    'time_slot': slot
                }
                used_slots[(course.section_id, slot.id)] = course.id
        
        return schedule
    
    def calculate_fitness(self, schedule):
        """Calculate fitness score (higher is better)"""
        if not schedule:
            return 0
        
        score = 1000  # Base score
        
        # Track conflicts
        teacher_slots = {}
        room_slots = {}
        section_slots = {}
        
        for course_id, assignment in schedule.items():
            course = assignment['course']
            slot = assignment['time_slot']
            room = assignment['room']
            
            # Teacher conflict
            key = (course.teacher_id, slot.id)
            if key in teacher_slots:
                score -= 100
            teacher_slots[key] = course_id
            
            # Room conflict
            key = (room.id, slot.id)
            if key in room_slots:
                score -= 100
            room_slots[key] = course_id
            
            # Section conflict
            key = (course.section_id, slot.id)
            if key in section_slots:
                score -= 100
            section_slots[key] = course_id
        
        # Reward scheduled courses
        score += len(schedule) * 10
        
        return max(0, score)
    
    def crossover(self, parent1, parent2):
        """Combine two parents"""
        child = {}
        keys = list(parent1.keys())
        random.shuffle(keys)
        
        split = len(keys) // 2
        for i, course_id in enumerate(keys):
            if i < split and course_id in parent1:
                child[course_id] = parent1[course_id]
            elif course_id in parent2:
                child[course_id] = parent2[course_id]
        
        return child
    
    def mutate(self, schedule):
        """Mutate a schedule"""
        if not schedule:
            return schedule
        
        course_ids = list(schedule.keys())
        if not course_ids:
            return schedule
        
        # Mutate random course
        course_id = random.choice(course_ids)
        course = schedule[course_id]['course']
        
        # Get new available slots
        used_slots = {}
        for cid, assign in schedule.items():
            used_slots[(assign['course'].section_id, assign['time_slot'].id)] = cid
        
        available = self.get_available_slots(course, used_slots)
        if available:
            slot, room = random.choice(available)
            schedule[course_id] = {
                'course': course,
                'teacher': self.teachers.get(course.teacher_id),
                'room': room,
                'time_slot': slot
            }
        
        return schedule
    
    def run(self):
        """Execute genetic algorithm"""
        self.initialize()
        
        if not self.courses or not self.time_slots:
            return None, "No courses or time slots found"
        
        # Create initial population
        population = []
        for _ in range(self.population_size):
            ind = self.create_individual()
            if ind:
                population.append(ind)
        
        if not population:
            return None, "Could not create initial schedule"
        
        best_schedule = None
        best_fitness = 0
        
        for gen in range(self.generations):
            # Evaluate fitness
            fitness_scores = [(self.calculate_fitness(ind), ind) for ind in population]
            fitness_scores.sort(reverse=True)
            
            # Update best
            if fitness_scores[0][0] > best_fitness:
                best_fitness = fitness_scores[0][0]
                best_schedule = copy.deepcopy(fitness_scores[0][1])
            
            # Selection - keep top 30%
            survivors = [ind for score, ind in fitness_scores[:self.population_size // 3]]
            
            # Create next generation
            new_population = survivors.copy()
            
            while len(new_population) < self.population_size:
                parent1 = random.choice(survivors)
                parent2 = random.choice(survivors)
                child = self.crossover(parent1, parent2)
                child = self.mutate(child)
                if child:
                    new_population.append(child)
            
            population = new_population
            
            # Early stop if good enough
            if best_fitness >= 1000 + len(self.courses) * 5:
                break
        
        return best_schedule, "Schedule generated successfully"
    
    def save_to_database(self, schedule):
        """Save schedule to database"""
        if not schedule:
            return 0
        
        # Clear existing entries
        TimetableEntry.query.filter_by(semester=self.semester).delete()
        
        saved = 0
        for course_id, assignment in schedule.items():
            entry = TimetableEntry(
                course_id=course_id,
                teacher_id=assignment['course'].teacher_id,
                room_id=assignment['room'].id,
                section_id=assignment['course'].section_id,
                time_slot_id=assignment['time_slot'].id,
                semester=self.semester
            )
            db.session.add(entry)
            saved += 1
        
        db.session.commit()
        return saved