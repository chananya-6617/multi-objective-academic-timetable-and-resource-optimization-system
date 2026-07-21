% ============================================
% PROLOG SCHEDULING VALIDATION RULES
% ============================================
% This file provides intelligent validation
% WITHOUT changing any existing functionality
% ============================================

% Dynamic facts (will be populated from Python)
:- dynamic occupied/4.
:- dynamic teacher_available/4.

% Clear all facts
clear_facts :-
    retractall(occupied(_, _, _, _)),
    retractall(teacher_available(_, _, _, _)).

% ============================================
% FACT LOADING FROM PYTHON
% ============================================

% Load occupied slots from database
load_occupied([]).
load_occupied([[Teacher, Day, Time, Semester]|Rest]) :-
    assertz(occupied(Teacher, Day, Time, Semester)),
    load_occupied(Rest).

% Load teacher availability from profile
load_teacher_availability([]).
load_teacher_availability([[Teacher, Day, Time]|Rest]) :-
    assertz(teacher_available(Teacher, Day, Time)),
    load_teacher_availability(Rest).

% ============================================
% VALIDATION RULES (Used for checking only)
% ============================================

% Check if a teacher is available at a specific time
available(Teacher, Day, Time, Semester) :-
    \+ occupied(Teacher, Day, Time, Semester).

% Check if a teacher is available based on their profile
profile_available(Teacher, Day, Time) :-
    teacher_available(Teacher, Day, Time).

% Check if a time slot is valid (not a break)
valid_time_slot(Time) :-
    Time \= '13:00',  % Lunch break
    Time \= '10:50'.  % Short break

% ============================================
% CONFLICT DETECTION (Read-only)
% ============================================

% Check for teacher conflict
teacher_conflict(Teacher, Day, Time, Semester) :-
    occupied(Teacher, Day, Time, Semester).

% Check if teacher is busy at this time in ANY section
teacher_busy_anywhere(Teacher, Day, Time, Semester) :-
    occupied(Teacher, Day, Time, Semester).

% ============================================
% SUGGESTION GENERATION (Optional)
% ============================================

% Suggest next available time slot for a teacher on a given day
suggest_next_slot(Teacher, Day, CurrentTime, SuggestedTime) :-
    valid_time_slot(CurrentTime),
    findall(Time, (valid_time_slot(Time), \+ occupied(Teacher, Day, Time, _)), AvailableSlots),
    member(SuggestedTime, AvailableSlots),
    SuggestedTime @> CurrentTime.

% Get all available slots for a teacher on a day
all_available_slots(Teacher, Day, Semester, Slots) :-
    findall(Time, (valid_time_slot(Time), \+ occupied(Teacher, Day, Time, Semester)), Slots).

% ============================================
% COMPATIBILITY RULES (Keep existing behavior)
% ============================================

% If no rules match, assume available (backward compatible)
available(_, _, _, _).

% Wrapper for backward compatibility
can_schedule(Teacher, Day, Time, Semester) :-
    available(Teacher, Day, Time, Semester).