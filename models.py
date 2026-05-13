from datetime import datetime
from database import DatabaseConnection

# Observer Pattern Classes
class Observer:
    """Base observer class"""
    def update(self, appointment_data):
        pass

class BillingObserver(Observer):
    """Observer for generating bills after appointment booking"""
    def update(self, appointment_data):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        
        # Generate bill automatically
        amount = 50.00  # Base consultation fee
        cursor.execute('''
            INSERT INTO billings (appointment_id, amount, status)
            VALUES (?, ?, ?)
        ''', (appointment_data['id'], amount, 'pending'))
        db.commit()
        print(f"Bill generated for appointment {appointment_data['id']} - Amount: ${amount}")

class NotificationObserver(Observer):
    """Observer for sending notifications"""
    def update(self, appointment_data):
        print(f"Notification sent: Appointment confirmed for {appointment_data['patient_name']} at {appointment_data['appointment_time']}")

class AppointmentNotifier:
    """Subject class that notifies observers"""
    def __init__(self):
        self._observers = []
    
    def attach(self, observer):
        self._observers.append(observer)
    
    def detach(self, observer):
        self._observers.remove(observer)
    
    def notify(self, appointment_data):
        for observer in self._observers:
            observer.update(appointment_data)

# Global notifier instance
appointment_notifier = AppointmentNotifier()
appointment_notifier.attach(BillingObserver())
appointment_notifier.attach(NotificationObserver())

# Data Models
class Patient:
    def __init__(self, name, phone, email, address):
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
    
    def save(self):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('''
            INSERT INTO patients (name, phone, email, address)
            VALUES (?, ?, ?, ?)
        ''', (self.name, self.phone, self.email, self.address))
        db.commit()
        return cursor.lastrowid
    
    @staticmethod
    def get_all():
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('SELECT * FROM patients')
        return cursor.fetchall()
    
    @staticmethod
    def find_by_id(patient_id):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
        return cursor.fetchone()

class Doctor:
    @staticmethod
    def get_all():
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('SELECT * FROM doctors')
        return cursor.fetchall()
    
    @staticmethod
    def check_availability(doctor_id, appointment_date, appointment_time):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('''
            SELECT * FROM appointments 
            WHERE doctor_id = ? AND appointment_date = ? AND appointment_time = ?
        ''', (doctor_id, appointment_date, appointment_time))
        existing = cursor.fetchone()
        return existing is None

class Appointment:
    def __init__(self, patient_id, doctor_id, appointment_date, appointment_time, reason):
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.appointment_date = appointment_date
        self.appointment_time = appointment_time
        self.reason = reason
    
    def save(self):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        
        # Check for conflicts (Observer pattern will be applied)
        cursor.execute('''
            INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, reason)
            VALUES (?, ?, ?, ?, ?)
        ''', (self.patient_id, self.doctor_id, self.appointment_date, self.appointment_time, self.reason))
        db.commit()
        appointment_id = cursor.lastrowid
        
        # Get patient name for notification
        patient = Patient.find_by_id(self.patient_id)
        
        # Notify observers (billing and notification)
        appointment_data = {
            'id': appointment_id,
            'patient_name': patient[1] if patient else 'Unknown',
            'appointment_time': self.appointment_time,
            'appointment_date': self.appointment_date
        }
        appointment_notifier.notify(appointment_data)
        
        return appointment_id
    
    @staticmethod
    def get_all_with_details():
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('''
            SELECT a.id, p.name as patient_name, d.name as doctor_name, 
                   a.appointment_date, a.appointment_time, a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            ORDER BY a.appointment_date DESC
        ''')
        return cursor.fetchall()
    
    @staticmethod
    def cancel(appointment_id):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('UPDATE appointments SET status = ? WHERE id = ?', ('cancelled', appointment_id))
        db.commit()
        return True

class Billing:
    @staticmethod
    def get_all():
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('''
            SELECT b.id, p.name, b.amount, b.status, b.payment_date
            FROM billings b
            JOIN appointments a ON b.appointment_id = a.id
            JOIN patients p ON a.patient_id = p.id
        ''')
        return cursor.fetchall()
    
    @staticmethod
    def pay(billing_id):
        db = DatabaseConnection()
        cursor = db.get_cursor()
        cursor.execute('''
            UPDATE billings 
            SET status = ?, payment_date = ? 
            WHERE id = ?
        ''', ('paid', datetime.now().strftime('%Y-%m-%d %H:%M:%S'), billing_id))
        db.commit()
        return True