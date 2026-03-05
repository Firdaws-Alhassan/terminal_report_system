// Lucky Star Academy Main JavaScript

// Auto-hide alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
});

// Calculate exam total
function calculateExamTotal(midSem, examScore) {
    return ((parseFloat(midSem) + parseFloat(examScore)) / 200) * 70;
}

// Get remarks based on score
function getRemarks(totalScore) {
    if (totalScore >= 80) return 'EXCELLENT';
    if (totalScore >= 70) return 'VERY GOOD';
    if (totalScore >= 60) return 'GOOD';
    if (totalScore >= 50) return 'CREDIT';
    if (totalScore >= 40) return 'PASS';
    return 'FAIL';
}

// Preview logo before upload
function previewLogo(input) {
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        reader.onload = function(e) {
            const preview = document.getElementById('logoPreview');
            if (preview) {
                preview.src = e.target.result;
                preview.style.display = 'block';
            }
        };
        reader.readAsDataURL(input.files[0]);
    }
}

// Calculate total fees
function calculateTotalFees() {
    const currentFees = parseFloat(document.getElementById('currentFees')?.value) || 0;
    const nextTermFees = parseFloat(document.getElementById('nextTermFees')?.value) || 0;
    const graduationLevy = parseFloat(document.getElementById('graduationLevy')?.value) || 0;
    
    const total = currentFees + nextTermFees + graduationLevy;
    const totalField = document.getElementById('totalFees');
    if (totalField) {
        totalField.value = total.toFixed(2);
    }
}

// Search functionality
function searchReports() {
    const input = document.getElementById('searchInput');
    if (!input) return;
    
    const filter = input.value.toUpperCase();
    const table = document.getElementById('reportsTable');
    if (!table) return;
    
    const rows = table.getElementsByTagName('tr');
    
    for (let i = 1; i < rows.length; i++) {
        const nameCell = rows[i].getElementsByTagName('td')[0]; // Student name column
        if (nameCell) {
            const textValue = nameCell.textContent || nameCell.innerText;
            if (textValue.toUpperCase().indexOf(filter) > -1) {
                rows[i].style.display = '';
            } else {
                rows[i].style.display = 'none';
            }
        }
    }
}

// Confirm delete
function confirmDelete(id, name) {
    if (confirm(`Are you sure you want to delete the report for ${name}?`)) {
        window.location.href = `/delete_report/${id}`;
    }
}

// Confirm teacher delete
function confirmTeacherDelete(id, name) {
    if (confirm(`Are you sure you want to delete teacher ${name}? This will also delete all their reports.`)) {
        window.location.href = `/admin/delete_teacher/${id}`;
    }
}

// Print report
function printReport() {
    window.print();
}

// Validate form
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;
    
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(function(field) {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    
    return isValid;
}