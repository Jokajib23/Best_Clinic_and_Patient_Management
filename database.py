import sqlite3
from sqlite3 import Error

class DatabaseConnection:
    """Singleton pattern for database connection"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.connection = None
            cls._instance.connect()
        return cls._instance
    
    def connect(self):
        try:
            self.connection = sqlite3.connect('clinic.db', check_same_thread=False)
            self.create_tables()
            print("Database connected successfully")
        except Error as e:
            print(f"Database connection error: {e}")
    
    def create_tables(self):
        cursor = self.connection.cursor()
        
        # Users table (NEW)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                role TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # Patients table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Doctors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialty TEXT,
                phone TEXT,
                available_days TEXT
            )
        ''')
        
        # Appointments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER,
                doctor_id INTEGER,
                appointment_date TEXT,
                appointment_time TEXT,
                status TEXT DEFAULT 'scheduled',
                reason TEXT,
                created_by INTEGER,
                FOREIGN KEY (patient_id) REFERENCES patients (id),
                FOREIGN KEY (doctor_id) REFERENCES doctors (id),
                FOREIGN KEY (created_by) REFERENCES users (id)
            )
        ''')
        
        # Billing table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS billings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                appointment_id INTEGER,
                amount REAL,
                status TEXT DEFAULT 'pending',
                payment_date TEXT,
                FOREIGN KEY (appointment_id) REFERENCES appointments (id)
            )
        ''')
        
        # Session logs table (for tracking)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        self.connection.commit()
        
        # Create default admin user if not exists
        self.create_default_users()
    
    def create_default_users(self):
        cursor = self.connection.cursor()
        
        # Check if users exist
        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]
        
        if count == 0:
            # Create default users (passwords are hashed)
            import hashlib
            
            default_users = [
                ('admin', hashlib.sha256('admin123'.encode()).hexdigest(), 'System Administrator', 'admin@clinic.com', 'admin'),
                ('receptionist', hashlib.sha256('reception123'.encode()).hexdigest(), 'Jane Reception', 'reception@clinic.com', 'receptionist'),
                ('doctor', hashlib.sha256('doctor123'.encode()).hexdigest(), 'Dr. John Smith', 'doctor@clinic.com', 'doctor')
            ]
            
            cursor.executemany('''
                INSERT INTO users (username, password, full_name, email, role)
                VALUES (?, ?, ?, ?, ?)
            ''', default_users)
            self.connection.commit()
            print("Default users created successfully!")
            print("Admin login: admin / admin123")
            print("Receptionist login: receptionist / reception123")
            print("Doctor login: doctor / doctor123")
    
    def get_cursor(self):
        return self.connection.cursor()
    
    def commit(self):
        self.connection.commit()
    
    def close(self):
        if self.connection:
            self.connection.close()