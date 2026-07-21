/**
 * Main JavaScript for Timetable Management System
 */

// Wait for DOM to load
document.addEventListener('DOMContentLoaded', function() {
    console.log('Timetable System Initialized');
    
    // Initialize all components
    initTooltips();
    initConfirmDialogs();
    initFormValidation();
    initPrintButton();
    initExportButton();
    initKeyboardShortcuts();
});

/**
 * Initialize Bootstrap tooltips
 */
function initTooltips() {
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Initialize confirmation dialogs for delete actions
 */
function initConfirmDialogs() {
    var deleteButtons = document.querySelectorAll('.delete-btn, a[onclick*="confirm"], a[href*="delete"]');
    
    deleteButtons.forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this item? This action cannot be undone.')) {
                e.preventDefault();
                return false;
            }
        });
    });
}

/**
 * Initialize form validation
 */
function initFormValidation() {
    var forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

/**
 * Initialize print button
 */
function initPrintButton() {
    var printBtn = document.getElementById('printTimetable');
    if (printBtn) {
        printBtn.addEventListener('click', function() {
            window.print();
        });
    }
}

/**
 * Initialize export button
 */
function initExportButton() {
    var exportBtn = document.getElementById('exportTimetable');
    if (exportBtn) {
        exportBtn.addEventListener('click', function() {
            exportToCSV();
        });
    }
}

/**
 * Export to CSV function
 */
function exportToCSV() {
    var tables = document.querySelectorAll('.timetable-table');
    
    if (tables.length === 0) {
        alert('No timetable data to export!');
        return;
    }
    
    var allCSV = [];
    
    tables.forEach(function(table, index) {
        var sectionDiv = table.closest('.timetable-section');
        var sectionHeading = sectionDiv ? sectionDiv.querySelector('h3') : null;
        var sectionName = sectionHeading ? sectionHeading.innerText.split('Section:')[1].split('(')[0].trim() : 'Section ' + (index + 1);
        
        allCSV.push(['"' + sectionName + '"']);
        allCSV.push([]);
        
        var csv = [];
        var rows = table.querySelectorAll('tr');
        
        rows.forEach(function(row) {
            var rowData = [];
            var cols = row.querySelectorAll('th, td');
            
            cols.forEach(function(col) {
                var text = '';
                var classCard = col.querySelector('.class-card');
                
                if (classCard) {
                    var courseCode = classCard.querySelector('strong') ? classCard.querySelector('strong').innerText : '';
                    var courseName = classCard.querySelector('small') ? classCard.querySelector('small').innerText : '';
                    var teacherSpan = Array.from(classCard.querySelectorAll('small')).find(s => s.innerHTML.includes('fa-chalkboard-user'));
                    var roomSpan = Array.from(classCard.querySelectorAll('small')).find(s => s.innerHTML.includes('fa-door-open'));
                    var timeSpan = Array.from(classCard.querySelectorAll('small')).find(s => s.innerHTML.includes('fa-clock'));
                    
                    var teacher = teacherSpan ? teacherSpan.innerText.replace('fa-chalkboard-user', '').trim() : '';
                    var room = roomSpan ? roomSpan.innerText.replace('fa-door-open', '').trim() : '';
                    var endTime = timeSpan ? timeSpan.innerText.replace('fa-clock', '').trim() : '';
                    
                    text = `${courseCode} - ${courseName}\nTeacher: ${teacher}\nRoom: ${room}\nUntil: ${endTime}`;
                } else {
                    text = col.innerText.trim();
                }
                
                text = text.replace(/,/g, ';');
                text = text.replace(/\n/g, ' | ');
                rowData.push('"' + text + '"');
            });
            
            csv.push(rowData.join(','));
        });
        
        allCSV.push(csv.join('\n'));
        allCSV.push('\n\n');
    });
    
    var csvContent = allCSV.join('\n');
    var blob = new Blob(["\uFEFF" + csvContent], { type: 'text/csv;charset=utf-8;' });
    var link = document.createElement('a');
    var url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', 'timetable_' + new Date().toISOString().slice(0,19).replace(/:/g, '-') + '.csv');
    link.style.display = 'none';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
    
    alert('Timetable exported successfully!');
}

/**
 * Initialize keyboard shortcuts
 */
function initKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'p') {
            e.preventDefault();
            window.print();
        }
        
        if (e.ctrlKey && e.key === 'e') {
            e.preventDefault();
            exportToCSV();
        }
    });
}

/**
 * Filter timetable by section
 */
function filterBySection(sectionName) {
    var sections = document.querySelectorAll('.timetable-section');
    
    sections.forEach(function(section) {
        var heading = section.querySelector('h3');
        var currentSection = heading ? heading.innerText.split('Section:')[1].split('(')[0].trim() : '';
        
        if (sectionName === 'all' || currentSection === sectionName) {
            section.style.display = 'block';
        } else {
            section.style.display = 'none';
        }
    });
}

/**
 * Add section filter dropdown if multiple sections exist
 */
function addSectionFilter() {
    var sections = document.querySelectorAll('.timetable-section');
    
    if (sections.length > 1 && !document.getElementById('sectionFilter')) {
        var cardHeader = document.querySelector('.card-header');
        if (cardHeader) {
            var filterDiv = document.createElement('div');
            filterDiv.id = 'sectionFilter';
            filterDiv.className = 'mt-2';
            filterDiv.innerHTML = `
                <div class="btn-group btn-group-sm" role="group">
                    <button type="button" class="btn btn-outline-primary" onclick="filterBySection('all')">All Sections</button>
                    ${Array.from(sections).map(section => {
                        var heading = section.querySelector('h3');
                        var sectionName = heading ? heading.innerText.split('Section:')[1].split('(')[0].trim() : '';
                        return `<button type="button" class="btn btn-outline-primary" onclick="filterBySection('${sectionName}')">${sectionName}</button>`;
                    }).join('')}
                </div>
            `;
            cardHeader.appendChild(filterDiv);
        }
    }
}

// Add filter if on timetable page
if (window.location.pathname.includes('/view')) {
    setTimeout(addSectionFilter, 500);
}

// Make functions globally available
window.exportToCSV = exportToCSV;
window.filterBySection = filterBySection;