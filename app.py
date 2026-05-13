from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from database import DatabaseConnection
from models import Patient, Doctor, Appointment, Billing
from auth import auth_manager
from datetime import datetime
from functools import wraps
import sys
from datetime import datetime

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'clinic_management_secret_key_2024'

# Make datetime available to templates
@app.context_processor
def inject_datetime():
    return {'datetime': datetime}

# Initialize database
db = DatabaseConnection()

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please login to access this page', 'warning')
                return redirect(url_for('login'))
            
            if isinstance(roles, str):
                roles_list = [roles]
            else:
                roles_list = roles
                
            if session.get('user_role') not in roles_list:
                flash('You do not have permission to access this page', 'danger')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# ============= AUTHENTICATION ROUTES =============

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    # If already logged in, redirect to dashboard
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember')
        
        # Get client IP and user agent
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent')
        
        # Authenticate
        success, user = auth_manager.authenticate(username, password, ip_address, user_agent)
        
        if success:
            # Store in session
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['user_fullname'] = user['full_name']
            session['user_role'] = user['role']
            session['user_email'] = user['email']
            
            if remember:
                session.permanent = True
            
            flash(f'Welcome back, {user["full_name"]}!', 'success')
            
            # Redirect based on role
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user['role'] == 'doctor':
                return redirect(url_for('doctor_dashboard'))
            else:
                return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('login'))

@app.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change user password"""
    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if new_password != confirm_password:
            flash('New passwords do not match', 'danger')
            return redirect(url_for('change_password'))
        
        if len(new_password) < 6:
            flash('Password must be at least 6 characters', 'danger')
            return redirect(url_for('change_password'))
        
        success, message = auth_manager.change_password(
            session['user_id'], old_password, new_password
        )
        
        if success:
            flash(message, 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(message, 'danger')
    
    return render_template('change_password.html')

@app.route('/profile')
@login_required
def profile():
    """User profile page"""
    user = auth_manager.get_user_by_id(session['user_id'])
    return render_template('profile.html', user=user)

# ============= USER MANAGEMENT (Admin Only) =============

@app.route('/admin/users')
@login_required
@role_required('admin')
def manage_users():
    """User management page (admin only)"""
    users = auth_manager.get_all_users()
    return render_template('manage_users.html', users=users)

@app.route('/admin/add-user', methods=['POST'])
@login_required
@role_required('admin')
def add_user():
    """Add new user (admin only)"""
    username = request.form.get('username')
    password = request.form.get('password')
    full_name = request.form.get('full_name')
    email = request.form.get('email')
    role = request.form.get('role')
    
    if not all([username, password, full_name, role]):
        flash('All fields are required', 'danger')
        return redirect(url_for('manage_users'))
    
    success, message = auth_manager.create_user(username, password, full_name, email, role)
    
    if success:
        flash(message, 'success')
    else:
        flash(message, 'danger')
    
    return redirect(url_for('manage_users'))

@app.route('/admin/toggle-user/<int:user_id>')
@login_required
@role_required('admin')
def toggle_user(user_id):
    """Toggle user active status"""
    success, message = auth_manager.toggle_user_status(user_id)
    flash(message, 'success' if success else 'danger')
    return redirect(url_for('manage_users'))

@app.route('/admin/delete-user/<int:user_id>')
@login_required
@role_required('admin')
def delete_user(user_id):
    """Delete user"""
    if user_id == session['user_id']:
        flash('You cannot delete your own account', 'danger')
        return redirect(url_for('manage_users'))
    
    success, message = auth_manager.delete_user(user_id)
    flash(message, 'success' if success else 'danger')
    return redirect(url_for('manage_users'))

# ============= DASHBOARD ROUTES (Protected) =============

@app.route('/')
@login_required
def dashboard():
    """Main dashboard - Receptionist view"""
    cursor = db.get_cursor()
    
    # Get statistics
    cursor.execute('SELECT COUNT(*) FROM patients')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM appointments')
    total_appointments = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM appointments WHERE status = "scheduled" AND appointment_date >= date("now")')
    upcoming_appointments = cursor.fetchone()[0]
    
    cursor.execute('SELECT SUM(amount) FROM billings WHERE status = "paid"')
    total_revenue = cursor.fetchone()[0] or 0
    
    return render_template('dashboard.html', 
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         upcoming_appointments=upcoming_appointments,
                         total_revenue=total_revenue)

@app.route('/admin/dashboard')
@login_required
@role_required('admin')
def admin_dashboard():
    """Admin dashboard with more statistics"""
    cursor = db.get_cursor()
    
    # Get all statistics
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM patients')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM doctors')
    total_doctors = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM appointments')
    total_appointments = cursor.fetchone()[0]
    
    cursor.execute('SELECT SUM(amount) FROM billings WHERE status = "paid"')
    total_revenue = cursor.fetchone()[0] or 0
    
    return render_template('admin_dashboard.html',
                         total_users=total_users,
                         total_patients=total_patients,
                         total_doctors=total_doctors,
                         total_appointments=total_appointments,
                         total_revenue=total_revenue)

@app.route('/doctor/dashboard')
@login_required
@role_required('doctor')
def doctor_dashboard():
    """Doctor dashboard - shows their appointments"""
    cursor = db.get_cursor()
    
    # Get doctor's appointments
    cursor.execute('''
        SELECT a.id, p.name, a.appointment_date, a.appointment_time, a.reason, a.status
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE d.name = ?
        ORDER BY a.appointment_date DESC
        LIMIT 10
    ''', (session['user_fullname'],))
    
    appointments = cursor.fetchall()
    
    return render_template('doctor_dashboard.html', appointments=appointments)

# ============= EXISTING ROUTES WITH PROTECTION =============

@app.route('/patients')
@login_required
def patients():
    all_patients = Patient.get_all()
    return render_template('patients.html', patients=all_patients)

@app.route('/add_patient', methods=['POST'])
@login_required
def add_patient():
    name = request.form.get('name')
    phone = request.form.get('phone')
    email = request.form.get('email')
    address = request.form.get('address')
    
    if not name:
        flash('Patient name is required', 'error')
        return redirect(url_for('patients'))
    
    patient = Patient(name, phone, email, address)
    patient.save()
    flash('Patient added successfully', 'success')
    return redirect(url_for('patients'))

@app.route('/appointments')
@login_required
def appointments():
    all_appointments = Appointment.get_all_with_details()
    doctors = Doctor.get_all()
    patients = Patient.get_all()
    return render_template('appointments.html', 
                         appointments=all_appointments, 
                         doctors=doctors, 
                         patients=patients)

@app.route('/book_appointment', methods=['POST'])
@login_required
def book_appointment():
    patient_id = request.form.get('patient_id')
    doctor_id = request.form.get('doctor_id')
    appointment_date = request.form.get('appointment_date')
    appointment_time = request.form.get('appointment_time')
    reason = request.form.get('reason')
    
    # Validate date
    if appointment_date < datetime.now().strftime('%Y-%m-%d'):
        flash('Cannot book appointment in the past', 'error')
        return redirect(url_for('appointments'))
    
    # Check availability
    if not Doctor.check_availability(doctor_id, appointment_date, appointment_time):
        flash('Doctor not available at this time', 'error')
        return redirect(url_for('appointments'))
    
    appointment = Appointment(patient_id, doctor_id, appointment_date, appointment_time, reason)
    appointment.save()
    flash('Appointment booked successfully! Bill has been generated.', 'success')
    return redirect(url_for('appointments'))

@app.route('/cancel_appointment/<int:appointment_id>')
@login_required
def cancel_appointment(appointment_id):
    Appointment.cancel(appointment_id)
    flash('Appointment cancelled successfully', 'success')
    return redirect(url_for('appointments'))

@app.route('/billing')
@login_required
def billing():
    all_bills = Billing.get_all()
    return render_template('billing.html', bills=all_bills)

@app.route('/pay_bill/<int:billing_id>')
@login_required
def pay_bill(billing_id):
    Billing.pay(billing_id)
    flash('Bill paid successfully', 'success')
    return redirect(url_for('billing'))

@app.route('/reports')
@login_required
@role_required(['admin', 'receptionist'])
def reports():
    cursor = db.get_cursor()
    
    cursor.execute('SELECT COUNT(*) FROM patients')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM appointments')
    total_appointments = cursor.fetchone()[0]
    
    cursor.execute('SELECT SUM(amount) FROM billings WHERE status = "paid"')
    total_revenue = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT SUM(amount) FROM billings WHERE status = "pending"')
    pending_payments = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT status, COUNT(*) FROM appointments GROUP BY status')
    appointment_stats = cursor.fetchall()
    
    return render_template('reports.html', 
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         total_revenue=total_revenue,
                         pending_payments=pending_payments,
                         appointment_stats=appointment_stats)

# API endpoints
@app.route('/api/stats')
@login_required
def api_stats():
    cursor = db.get_cursor()
    
    cursor.execute('SELECT COUNT(*) FROM patients')
    total_patients = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM appointments')
    total_appointments = cursor.fetchone()[0]
    
    cursor.execute('SELECT SUM(amount) FROM billings WHERE status = "paid"')
    total_revenue = cursor.fetchone()[0] or 0
    
    cursor.execute('SELECT SUM(amount) FROM billings WHERE status = "pending"')
    pending_payments = cursor.fetchone()[0] or 0
    
    return jsonify({
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'total_revenue': total_revenue,
        'pending_payments': pending_payments
    })

@app.route('/api/appointments')
@login_required
def api_appointments():
    appointments = Appointment.get_all_with_details()
    result = []
    for app in appointments:
        result.append({
            'id': app[0],
            'patient_name': app[1],
            'doctor_name': app[2],
            'appointment_date': app[3],
            'appointment_time': app[4],
            'status': app[5]
        })
    return jsonify(result)

@app.route('/api/doctor/<int:doctor_id>/schedule')
@login_required
def api_doctor_schedule(doctor_id):
    cursor = db.get_cursor()
    cursor.execute('''
        SELECT appointment_date, appointment_time, status
        FROM appointments
        WHERE doctor_id = ? AND appointment_date >= date('now')
        ORDER BY appointment_date, appointment_time
    ''', (doctor_id,))
    schedule = cursor.fetchall()
    
    return jsonify([{
        'date': s[0],
        'time': s[1],
        'status': s[2]
    } for s in schedule])

@app.route('/api/appointment/<int:appointment_id>/complete', methods=['POST'])
@login_required
@role_required('doctor')
def complete_appointment(appointment_id):
    """Mark appointment as completed"""
    try:
        cursor = db.get_cursor()
        cursor.execute('''
            UPDATE appointments 
            SET status = 'completed' 
            WHERE id = ?
        ''', (appointment_id,))
        db.commit()
        return jsonify({'success': True, 'message': 'Appointment marked as completed'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("Clinic Management System Starting...")
    print("=" * 50)
    print("Default Login Credentials:")
    print("  Admin:        admin / admin123")
    print("  Receptionist: receptionist / reception123")
    print("  Doctor:       doctor / doctor123")
    print("=" * 50)
    print("Server running at: http://localhost:5000")
    print("=" * 50)
    
    app.run(debug=True, host='127.0.0.1', port=5000)