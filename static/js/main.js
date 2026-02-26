// ============================================
// Umbrella - Main JavaScript
// ============================================

// ---- Mobile Nav Toggle ----
function toggleNav() {
    const navLinks = document.querySelector('.nav-links');
    const navUser = document.querySelector('.nav-user');
    if (navLinks) navLinks.classList.toggle('show');
    if (navUser) navUser.classList.toggle('show');
}

// ---- Modal Functions ----
function openModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.add('active');
        // Focus first input
        setTimeout(() => {
            const input = modal.querySelector('input:not([type="hidden"]), select');
            if (input) input.focus();
        }, 100);
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('active');
    }
}

// Close modal on backdrop click
document.addEventListener('click', (e) => {
    if (e.target.classList.contains('modal-backdrop')) {
        e.target.classList.remove('active');
    }
});

// Close modal on Escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        document.querySelectorAll('.modal-backdrop.active').forEach(modal => {
            modal.classList.remove('active');
        });
    }
});

// ---- Auto-dismiss flash messages ----
document.addEventListener('DOMContentLoaded', () => {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
});

// ---- Confirm dangerous actions ----
document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', (e) => {
        if (!confirm(el.dataset.confirm)) {
            e.preventDefault();
        }
    });
});

// ---- AJAX Attendance Marking (used in day_view and dashboard) ----
async function markAttendance(subjectId, dateStr, status, csrfToken) {
    try {
        const res = await fetch('/api/mark', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
            },
            body: JSON.stringify({
                subject_id: subjectId,
                date: dateStr,
                status: status,
            }),
        });
        const data = await res.json();
        if (data.ok) {
            return data;
        } else {
            console.error('Mark failed:', data.error);
            return null;
        }
    } catch (err) {
        console.error('Network error:', err);
        return null;
    }
}

async function markBulk(dateStr, status, csrfToken) {
    try {
        const res = await fetch('/api/mark-bulk', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
            },
            body: JSON.stringify({
                date: dateStr,
                status: status,
            }),
        });
        const data = await res.json();
        if (data.ok) {
            return data;
        } else {
            console.error('Bulk mark failed:', data.error);
            return null;
        }
    } catch (err) {
        console.error('Network error:', err);
        return null;
    }
}

// ---- Get CSRF Token from meta or hidden input ----
function getCsrfToken() {
    const meta = document.querySelector('meta[name="csrf-token"]');
    if (meta) return meta.content;
    const input = document.querySelector('input[name="csrf_token"]');
    if (input) return input.value;
    return '';
}
