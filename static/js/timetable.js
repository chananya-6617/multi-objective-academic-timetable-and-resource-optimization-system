let currentSemester = 1;
let timetableData = null;
let draggedCourse = null;

document.addEventListener('DOMContentLoaded', function() {
    loadTimetable();
    const semesterSelect = document.getElementById('semesterSelect');
    if (semesterSelect) {
        semesterSelect.addEventListener('change', function() {
            currentSemester = parseInt(this.value);
            loadTimetable();
        });
    }
    const aiBtn = document.getElementById('aiScheduleBtn');
    if (aiBtn) {
        aiBtn.addEventListener('click', runAIScheduling);
    }
});

function loadTimetable() {
    const container = document.getElementById('timetableContainer');
    if (container) {
        container.innerHTML = '<div class="text-center p-5"><div class="spinner-border text-primary"></div><p>Loading...</p></div>';
    }
    fetch(`/api/timetable_data/${currentSemester}`)
        .then(response => response.json())
        .then(data => {
            timetableData = data;
            renderTimetable(data);
        })
        .catch(error => {
            console.error('Error:', error);
            const container = document.getElementById('timetableContainer');
            if (container) {
                container.innerHTML = '<div class="alert alert-danger">Error loading timetable</div>';
            }
        });
}

function renderTimetable(data) {
    const container = document.getElementById('timetableContainer');
    if (!container) return;
    
    let html = `<div class="timetable-grid"><div class="timetable-header"><div>Time</div>`;
    for (let day of data.days) html += `<div>${day}</div>`;
    html += `</div>`;
    
    for (let timeSlot of data.time_slots) {
        html += `<div class="timetable-row">`;
        html += `<div class="time-label"><strong>${timeSlot}</strong></div>`;
        
        for (let day of data.days) {
            const cell = data.grid[day][timeSlot];
            
            if (cell && cell.is_break) {
                html += `<div class="break-card ${cell.break_name === 'Lunch Break' ? 'lunch' : ''}">
                    <i class="fas fa-${cell.break_name === 'Lunch Break' ? 'utensils' : 'coffee'}"></i><br>
                    <strong>${cell.break_name}</strong>
                </div>`;
            } else if (cell && cell.entry) {
                const e = cell.entry;
                html += `<div class="drop-zone" data-time-slot="${timeSlot}" data-day="${day}" data-status="occupied">
                    <div class="course-card" draggable="true" data-entry-id="${e.id}" data-teacher-name="${e.teacher_name}">
                        <button class="delete-btn" onclick="deleteEntry(${e.id})">×</button>
                        <strong>${e.course_code}</strong>
                        <small>${e.course_name}</small>
                        <small>👨‍🏫 ${e.teacher_name}</small>
                        <small>🏠 ${e.room_number}</small>
                        <small>📚 ${e.section_name}</small>
                        <small>⏱️ ${e.duration_hours}h</small>
                    </div>
                </div>`;
            } else {
                html += `<div class="drop-zone slot-available" data-time-slot="${timeSlot}" data-day="${day}" data-status="available">
                    <div class="text-center">✅ Available</div>
                </div>`;
            }
        }
        html += `</div>`;
    }
    html += `</div>`;
    
    container.innerHTML = html;
    initDragDrop();
}

function initDragDrop() {
    const draggables = document.querySelectorAll('.course-card[draggable="true"]');
    const dropZones = document.querySelectorAll('.drop-zone');
    
    draggables.forEach(drag => {
        drag.addEventListener('dragstart', function(e) {
            draggedCourse = {
                entryId: parseInt(this.dataset.entryId),
                teacherName: this.dataset.teacherName,
                element: this
            };
            this.classList.add('dragging');
            e.dataTransfer.setData('text/plain', this.dataset.entryId);
            e.dataTransfer.effectAllowed = 'move';
        });
        drag.addEventListener('dragend', function() {
            if (draggedCourse) draggedCourse.element.classList.remove('dragging');
            draggedCourse = null;
            document.querySelectorAll('.drop-zone').forEach(z => z.classList.remove('drag-over'));
        });
    });
    
    dropZones.forEach(zone => {
        zone.addEventListener('dragover', function(e) {
            e.preventDefault();
            if (zone.dataset.status === 'available') {
                e.dataTransfer.dropEffect = 'move';
                zone.classList.add('drag-over');
            } else {
                e.dataTransfer.dropEffect = 'none';
            }
        });
        zone.addEventListener('dragleave', () => zone.classList.remove('drag-over'));
        zone.addEventListener('drop', handleDrop);
    });
}

async function handleDrop(e) {
    e.preventDefault();
    this.classList.remove('drag-over');
    
    if (!draggedCourse) return;
    
    const timeSlot = this.dataset.timeSlot;
    const day = this.dataset.day;
    
    if (this.dataset.status !== 'available') {
        showToast('This slot is not available!', 'error');
        return;
    }
    
    console.log(`Dropping course ${draggedCourse.entryId} to ${day} ${timeSlot}`);
    
    try {
        const response = await fetch('/api/update_timetable_slot', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                entry_id: draggedCourse.entryId,
                day: day,
                time_slot: timeSlot,
                semester: currentSemester
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showToast('Schedule updated!', 'success');
            loadTimetable();
        } else {
            showToast(result.message || 'Update failed', 'error');
            this.style.backgroundColor = '#fff3f3';
            setTimeout(() => this.style.backgroundColor = '', 2000);
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('An error occurred', 'error');
    }
}

async function runAIScheduling() {
    const btn = document.getElementById('aiScheduleBtn');
    if (!btn) return;
    
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> AI Optimizing...';
    
    try {
        const response = await fetch('/api/auto_schedule', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ semester: currentSemester })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showToast(`✅ AI Schedule Generated! ${result.scheduled_courses} courses scheduled.`, 'success');
            loadTimetable();
        } else {
            showToast(`❌ AI Scheduling failed: ${result.message}`, 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Error running AI scheduler', 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-magic"></i> AI Auto Schedule';
    }
}

async function deleteEntry(entryId) {
    if (!confirm('Remove this scheduled class?')) return;
    
    try {
        const response = await fetch(`/api/delete_entry/${entryId}`, { method: 'DELETE' });
        const result = await response.json();
        if (result.success) {
            showToast('Entry removed', 'success');
            loadTimetable();
        } else {
            showToast('Error removing entry', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Error removing entry', 'error');
    }
}

function showSuggestions(suggestions) {
    const box = document.getElementById('suggestionBox');
    if (!box) return;
    
    box.innerHTML = `<div class="alert alert-success mt-3">
        <strong><i class="fas fa-lightbulb"></i> Suggested Slots:</strong><br>
        ${suggestions.map(s => `<span class="badge bg-success m-1">${s}</span>`).join('')}
    </div>`;
    box.style.display = 'block';
    setTimeout(() => box.style.display = 'none', 5000);
}

function showToast(message, type) {
    let container = document.getElementById('toastContainer');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toastContainer';
        container.style.cssText = 'position:fixed;bottom:20px;right:20px;z-index:1000';
        document.body.appendChild(container);
    }
    
    const toast = document.createElement('div');
    toast.className = `alert alert-${type === 'error' ? 'danger' : 'success'} conflict-toast`;
    toast.style.cssText = 'animation: slideIn 0.3s ease-out; margin-top: 10px;';
    toast.innerHTML = `<i class="fas fa-${type === 'error' ? 'exclamation-circle' : 'check-circle'}"></i> ${message}
        <button type="button" class="btn-close float-end" style="font-size: 10px;" onclick="this.parentElement.remove()"></button>
        <div style="clear:both"></div>`;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 5000);
}