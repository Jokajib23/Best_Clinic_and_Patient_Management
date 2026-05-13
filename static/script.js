// Clinic Management System - Frontend JavaScript
// Improves user experience with dynamic interactions and real-time validation

class ClinicManagementSystem {
    constructor() {
        this.initializeEventListeners();
        this.initializeDateTimePickers();
        this.loadRealTimeStats();
        this.setupAutoRefresh();
    }

    initializeEventListeners() {
        // Form validation listeners
        document.querySelectorAll('form').forEach(form => {
            form.addEventListener('submit', (e) => this.validateForm(e));
        });

        // Real-time input validation
        document.querySelectorAll('input, select, textarea').forEach(field => {
            field.addEventListener('blur', () => this.validateField(field));
            field.addEventListener('input', () => this.clearFieldError(field));
        });

        // Search functionality
        const searchInput = document.getElementById('globalSearch');
        if (searchInput) {
            searchInput.addEventListener('keyup', (e) => this.globalSearch(e.target.value));
        }

        // Date range filters
        const dateRangeStart = document.getElementById('dateRangeStart');
        const dateRangeEnd = document.getElementById('dateRangeEnd');
        if (dateRangeStart && dateRangeEnd) {
            dateRangeStart.addEventListener('change', () => this.filterByDateRange());
            dateRangeEnd.addEventListener('change', () => this.filterByDateRange());
        }

        // Export buttons
        const exportBtn = document.getElementById('exportData');
        if (exportBtn) {
            exportBtn.addEventListener('click', () => this.exportToCSV());
        }

        // Print button
        const printBtn = document.getElementById('printReport');
        if (printBtn) {
            printBtn.addEventListener('click', () => this.printReport());
        }
    }

    initializeDateTimePickers() {
        // Set min date to today for appointment booking
        const dateInputs = document.querySelectorAll('input[type="date"]');
        const today = new Date().toISOString().split('T')[0];
        
        dateInputs.forEach(input => {
            if (input.id === 'appointment_date' || input.name === 'appointment_date') {
                input.setAttribute('min', today);
            }
        });

        // Set time restrictions (9 AM to 5 PM only)
        const timeInputs = document.querySelectorAll('input[type="time"]');
        timeInputs.forEach(input => {
            input.setAttribute('min', '09:00');
            input.setAttribute('max', '17:00');
            input.addEventListener('change', () => this.validateTimeSlot(input));
        });
    }

    validateForm(event) {
        const form = event.target;
        let isValid = true;

        // Validate all required fields
        const requiredFields = form.querySelectorAll('[required]');
        requiredFields.forEach(field => {
            if (!field.value.trim()) {
                this.showError(field, `${field.placeholder || field.name} is required`);
                isValid = false;
            }
        });

        // Validate email format
        const emailFields = form.querySelectorAll('input[type="email"]');
        emailFields.forEach(emailField => {
            if (emailField.value && !this.isValidEmail(emailField.value)) {
                this.showError(emailField, 'Please enter a valid email address');
                isValid = false;
            }
        });

        // Validate phone number
        const phoneFields = form.querySelectorAll('input[type="tel"]');
        phoneFields.forEach(phoneField => {
            if (phoneField.value && !this.isValidPhone(phoneField.value)) {
                this.showError(phoneField, 'Please enter a valid phone number');
                isValid = false;
            }
        });

        if (!isValid) {
            event.preventDefault();
            this.scrollToFirstError();
        }
    }

    validateField(field) {
        if (field.hasAttribute('required') && !field.value.trim()) {
            this.showError(field, `${field.placeholder || field.name} is required`);
            return false;
        }

        if (field.type === 'email' && field.value && !this.isValidEmail(field.value)) {
            this.showError(field, 'Invalid email format');
            return false;
        }

        if (field.type === 'tel' && field.value && !this.isValidPhone(field.value)) {
            this.showError(field, 'Invalid phone number');
            return false;
        }

        this.clearFieldError(field);
        return true;
    }

    validateTimeSlot(timeInput) {
        const selectedTime = timeInput.value;
        if (selectedTime < '09:00' || selectedTime > '17:00') {
            this.showError(timeInput, 'Appointments only available between 9:00 AM and 5:00 PM');
            timeInput.value = '';
            return false;
        }
        this.clearFieldError(timeInput);
        return true;
    }

    showError(field, message) {
        field.classList.add('error');
        let errorDiv = field.parentElement.querySelector('.error-message');
        if (!errorDiv) {
            errorDiv = document.createElement('div');
            errorDiv.className = 'error-message';
            field.parentElement.appendChild(errorDiv);
        }
        errorDiv.textContent = message;
        errorDiv.style.color = '#dc3545';
        errorDiv.style.fontSize = '12px';
        errorDiv.style.marginTop = '5px';
    }

    clearFieldError(field) {
        field.classList.remove('error');
        const errorDiv = field.parentElement.querySelector('.error-message');
        if (errorDiv) {
            errorDiv.remove();
        }
    }

    isValidEmail(email) {
        const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return re.test(email);
    }

    isValidPhone(phone) {
        const re = /^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$/;
        return re.test(phone);
    }

    scrollToFirstError() {
        const firstError = document.querySelector('.error');
        if (firstError) {
            firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
    }

    globalSearch(searchTerm) {
        if (!searchTerm || searchTerm.length < 2) {
            this.showAllRows();
            return;
        }

        const tables = document.querySelectorAll('.data-table table');
        tables.forEach(table => {
            const rows = table.querySelectorAll('tbody tr');
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(searchTerm.toLowerCase())) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }

    showAllRows() {
        const tables = document.querySelectorAll('.data-table table tbody tr');
        tables.forEach(row => {
            row.style.display = '';
        });
    }

    filterByDateRange() {
        const startDate = document.getElementById('dateRangeStart')?.value;
        const endDate = document.getElementById('dateRangeEnd')?.value;
        
        if (!startDate && !endDate) return;

        const dateColumns = document.querySelectorAll('table td:nth-child(4)');
        dateColumns.forEach((cell, index) => {
            const row = cell.parentElement;
            const cellDate = cell.textContent;
            
            if (startDate && endDate) {
                if (cellDate >= startDate && cellDate <= endDate) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            } else if (startDate) {
                if (cellDate >= startDate) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            } else if (endDate) {
                if (cellDate <= endDate) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            }
        });
    }

    exportToCSV() {
        const table = document.querySelector('.data-table table');
        if (!table) return;

        const csv = [];
        const rows = table.querySelectorAll('tr');

        for (let i = 0; i < rows.length; i++) {
            const row = [];
            const cols = rows[i].querySelectorAll('td, th');
            
            for (let j = 0; j < cols.length; j++) {
                let data = cols[j].textContent;
                data = data.replace(/,/g, ';'); // Remove commas for CSV
                row.push(data);
            }
            csv.push(row.join(','));
        }

        // Download CSV
        const blob = new Blob([csv.join('\n')], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.setAttribute('hidden', '');
        a.setAttribute('href', url);
        a.setAttribute('download', `clinic_report_${new Date().toISOString()}.csv`);
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        
        this.showNotification('Report exported successfully!', 'success');
    }

    printReport() {
        const printContent = document.querySelector('.data-table') || document.querySelector('.stats-grid');
        if (!printContent) return;

        const originalTitle = document.title;
        document.title = 'Clinic Management Report';
        
        const printWindow = window.open('', '_blank');
        printWindow.document.write(`
            <html>
                <head>
                    <title>Clinic Management Report</title>
                    <style>
                        body { font-family: Arial, sans-serif; margin: 20px; }
                        table { width: 100%; border-collapse: collapse; }
                        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                        th { background-color: #f2f2f2; }
                        @media print {
                            body { margin: 0; }
                            .no-print { display: none; }
                        }
                    </style>
                </head>
                <body>
                    <h1>Clinic Management Report</h1>
                    <p>Generated on: ${new Date().toLocaleString()}</p>
                    ${printContent.outerHTML}
                </body>
            </html>
        `);
        
        printWindow.document.close();
        printWindow.print();
        printWindow.close();
        
        document.title = originalTitle;
    }

    loadRealTimeStats() {
        // Auto-refresh statistics every 30 seconds
        setInterval(() => {
            this.updateStatistics();
        }, 30000);
    }

    async updateStatistics() {
        try {
            const response = await fetch('/api/stats');
            if (response.ok) {
                const stats = await response.json();
                this.updateDashboardStats(stats);
            }
        } catch (error) {
            console.log('Real-time stats update failed:', error);
        }
    }

    updateDashboardStats(stats) {
        const statNumbers = document.querySelectorAll('.stat-number');
        if (statNumbers.length >= 4) {
            statNumbers[0].textContent = stats.total_patients || 0;
            statNumbers[1].textContent = stats.total_appointments || 0;
            statNumbers[2].textContent = `$${stats.total_revenue || 0}`;
            statNumbers[3].textContent = `$${stats.pending_payments || 0}`;
        }
    }

    setupAutoRefresh() {
        // Optional: Auto-refresh appointments page every 60 seconds
        if (window.location.pathname === '/appointments') {
            setInterval(() => {
                this.refreshAppointments();
            }, 60000);
        }
    }

    async refreshAppointments() {
        const appointmentsTable = document.querySelector('.data-table table tbody');
        if (!appointmentsTable) return;

        try {
            const response = await fetch('/api/appointments');
            if (response.ok) {
                const appointments = await response.json();
                this.updateAppointmentsTable(appointmentsTable, appointments);
                this.showNotification('Appointments list refreshed', 'info');
            }
        } catch (error) {
            console.log('Auto-refresh failed:', error);
        }
    }

    updateAppointmentsTable(tableBody, appointments) {
        tableBody.innerHTML = '';
        appointments.forEach(app => {
            const row = tableBody.insertRow();
            row.innerHTML = `
                <td>${app.id}</td>
                <td>${app.patient_name}</td>
                <td>${app.doctor_name}</td>
                <td>${app.appointment_date}</td>
                <td>${app.appointment_time}</td>
                <td><span class="status ${app.status}">${app.status}</span></td>
                <td>${app.status === 'scheduled' ? '<a href="/cancel_appointment/' + app.id + '" class="btn-small">Cancel</a>' : ''}</td>
            `;
        });
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 12px 20px;
            background: ${type === 'success' ? '#28a745' : type === 'error' ? '#dc3545' : '#17a2b8'};
            color: white;
            border-radius: 5px;
            z-index: 9999;
            animation: slideIn 0.3s ease-out;
        `;

        document.body.appendChild(notification);

        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease-out';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }

    async loadDoctorSchedule(doctorId) {
        if (!doctorId) return;

        try {
            const response = await fetch(`/api/doctor/${doctorId}/schedule`);
            if (response.ok) {
                const schedule = await response.json();
                this.displayDoctorSchedule(schedule);
            }
        } catch (error) {
            console.log('Failed to load doctor schedule:', error);
        }
    }

    displayDoctorSchedule(schedule) {
        const scheduleDiv = document.getElementById('doctorSchedule');
        if (!scheduleDiv) return;

        scheduleDiv.innerHTML = '<h4>Doctor Schedule</h4>';
        const ul = document.createElement('ul');
        
        schedule.forEach(slot => {
            const li = document.createElement('li');
            li.textContent = `${slot.date} - ${slot.time} (${slot.status})`;
            ul.appendChild(li);
        });
        
        scheduleDiv.appendChild(ul);
    }

    calculateAge(dob) {
        if (!dob) return '';
        const birthDate = new Date(dob);
        const today = new Date();
        let age = today.getFullYear() - birthDate.getFullYear();
        const monthDiff = today.getMonth() - birthDate.getMonth();
        
        if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
            age--;
        }
        
        return age;
    }

    formatCurrency(amount) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD'
        }).format(amount);
    }

    formatDate(dateString) {
        const options = { year: 'numeric', month: 'long', day: 'numeric' };
        return new Date(dateString).toLocaleDateString(undefined, options);
    }

    showLoadingSpinner() {
        const spinner = document.createElement('div');
        spinner.className = 'loading-spinner';
        spinner.innerHTML = '<div class="spinner"></div>';
        spinner.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            z-index: 10000;
        `;
        document.body.appendChild(spinner);
        return spinner;
    }

    hideLoadingSpinner(spinner) {
        if (spinner) spinner.remove();
    }
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .error {
        border: 1px solid #dc3545 !important;
        background-color: #fff8f8 !important;
    }
    
    .loading-spinner .spinner {
        width: 40px;
        height: 40px;
        border: 4px solid #f3f3f3;
        border-top: 4px solid #667eea;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .status {
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        text-transform: capitalize;
    }
    
    .status.scheduled {
        background-color: #d4edda;
        color: #155724;
    }
    
    .status.cancelled {
        background-color: #f8d7da;
        color: #721c24;
    }
    
    .status.completed {
        background-color: #d1ecf1;
        color: #0c5460;
    }
    
    .btn-small {
        padding: 4px 8px;
        font-size: 12px;
        background-color: #dc3545;
        color: white;
        text-decoration: none;
        border-radius: 3px;
        transition: background-color 0.3s;
    }
    
    .btn-small:hover {
        background-color: #c82333;
    }
    
    .search-bar {
        margin-bottom: 20px;
        padding: 10px;
        border: 1px solid #ddd;
        border-radius: 5px;
        width: 100%;
        max-width: 300px;
    }
    
    .filter-controls {
        display: flex;
        gap: 10px;
        margin-bottom: 20px;
        flex-wrap: wrap;
    }
    
    .filter-controls input {
        padding: 8px;
        border: 1px solid #ddd;
        border-radius: 5px;
    }
    
    .action-buttons {
        display: flex;
        gap: 10px;
        margin-bottom: 20px;
    }
    
    .action-buttons button {
        padding: 8px 15px;
        background-color: #667eea;
        color: white;
        border: none;
        border-radius: 5px;
        cursor: pointer;
        transition: background-color 0.3s;
    }
    
    .action-buttons button:hover {
        background-color: #5a67d8;
    }
`;

document.head.appendChild(style);

// Initialize the system when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.clinicSystem = new ClinicManagementSystem();
    
    // Add search bar to pages with tables
    const dataTables = document.querySelectorAll('.data-table');
    if (dataTables.length > 0 && !document.getElementById('globalSearch')) {
        const searchHtml = `
            <div class="search-bar-container" style="margin-bottom: 20px;">
                <input type="text" id="globalSearch" class="search-bar" 
                       placeholder="🔍 Search patients, appointments, or bills...">
            </div>
        `;
        dataTables[0].insertAdjacentHTML('beforebegin', searchHtml);
    }
    
    // Add filter controls to appointments page
    if (window.location.pathname === '/appointments') {
        const filterHtml = `
            <div class="filter-controls">
                <input type="date" id="dateRangeStart" placeholder="Start Date">
                <input type="date" id="dateRangeEnd" placeholder="End Date">
                <select id="statusFilter">
                    <option value="">All Statuses</option>
                    <option value="scheduled">Scheduled</option>
                    <option value="cancelled">Cancelled</option>
                    <option value="completed">Completed</option>
                </select>
            </div>
            <div class="action-buttons">
                <button id="exportData">📊 Export to CSV</button>
                <button id="printReport">🖨️ Print Report</button>
            </div>
        `;
        
        const formContainer = document.querySelector('.form-container');
        if (formContainer) {
            formContainer.insertAdjacentHTML('afterend', filterHtml);
            
            // Add status filter functionality
            const statusFilter = document.getElementById('statusFilter');
            if (statusFilter) {
                statusFilter.addEventListener('change', (e) => {
                    const status = e.target.value;
                    const rows = document.querySelectorAll('.data-table table tbody tr');
                    rows.forEach(row => {
                        const statusCell = row.querySelector('td:nth-child(6)');
                        if (statusCell) {
                            if (!status || statusCell.textContent.toLowerCase() === status) {
                                row.style.display = '';
                            } else {
                                row.style.display = 'none';
                            }
                        }
                    });
                });
            }
        }
    }
    
    // Add tooltips
    const tooltipElements = document.querySelectorAll('[title]');
    tooltipElements.forEach(el => {
        el.addEventListener('mouseenter', (e) => {
            const tooltip = document.createElement('div');
            tooltip.className = 'custom-tooltip';
            tooltip.textContent = el.getAttribute('title');
            tooltip.style.cssText = `
                position: absolute;
                background: #333;
                color: white;
                padding: 5px 10px;
                border-radius: 5px;
                font-size: 12px;
                z-index: 1000;
                pointer-events: none;
            `;
            document.body.appendChild(tooltip);
            
            const rect = el.getBoundingClientRect();
            tooltip.style.left = `${rect.left}px`;
            tooltip.style.top = `${rect.top - 30}px`;
            
            el.addEventListener('mouseleave', () => tooltip.remove(), { once: true });
        });
    });
    
    // Add confirmation dialogs for destructive actions
    const cancelLinks = document.querySelectorAll('a[href*="cancel_appointment"]');
    cancelLinks.forEach(link => {
        link.addEventListener('click', (e) => {
            if (!confirm('Are you sure you want to cancel this appointment?')) {
                e.preventDefault();
            }
        });
    });
    
    const payButtons = document.querySelectorAll('a[href*="pay_bill"]');
    payButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            if (!confirm('Confirm payment for this bill?')) {
                e.preventDefault();
            }
        });
    });
});

// Add CSS for responsive design
const responsiveCSS = document.createElement('style');
responsiveCSS.textContent = `
    @media (max-width: 768px) {
        .dashboard {
            grid-template-columns: 1fr;
        }
        
        .data-table {
            overflow-x: auto;
        }
        
        nav .container {
            flex-direction: column;
        }
        
        nav ul {
            margin-top: 10px;
            flex-wrap: wrap;
            justify-content: center;
        }
        
        .form-container input,
        .form-container select,
        .form-container textarea {
            font-size: 16px; /* Prevent zoom on mobile */
        }
        
        .stats-grid {
            grid-template-columns: 1fr;
        }
        
        .filter-controls {
            flex-direction: column;
        }
        
        .action-buttons {
            flex-direction: column;
        }
        
        .action-buttons button {
            width: 100%;
        }
    }
    
    @media print {
        nav, .form-container, .action-buttons, .filter-controls, .search-bar-container {
            display: none !important;
        }
        
        .data-table {
            box-shadow: none;
            padding: 0;
        }
        
        body {
            background: white;
        }
    }
`;

document.head.appendChild(responsiveCSS);