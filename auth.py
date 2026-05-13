import hashlib
import secrets
from datetime import datetime
from database import DatabaseConnection

class AuthManager:
    """Manages user authentication and session"""
    
    def __init__(self):
        self.db = DatabaseConnection()
        self.current_user = None
    
    def hash_password(self, password):
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password, hashed):
        """Verify password against hash"""
        return self.hash_password(password) == hashed
    
    def authenticate(self, username, password, ip_address=None, user_agent=None):
        """Authenticate user and create session"""
        cursor = self.db.get_cursor()
        
        cursor.execute('''
            SELECT id, username, password, full_name, email, role, is_active
            FROM users
            WHERE username = ?
        ''', (username,))
        
        user = cursor.fetchone()
        
        if user and user[6] == 1 and self.verify_password(password, user[2]):
            # Update last login
            cursor.execute('''
                UPDATE users 
                SET last_login = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (user[0],))
            
            # Log session
            cursor.execute('''
                INSERT INTO sessions (user_id, ip_address, user_agent)
                VALUES (?, ?, ?)
            ''', (user[0], ip_address, user_agent))
            
            self.db.commit()
            
            # Store current user
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'full_name': user[3],
                'email': user[4],
                'role': user[5],
                'is_active': user[6]
            }
            
            return True, self.current_user
        
        return False, None
    
    def logout(self, user_id):
        """Logout user"""
        self.current_user = None
        return True
    
    def change_password(self, user_id, old_password, new_password):
        """Change user password"""
        cursor = self.db.get_cursor()
        
        # Verify old password
        cursor.execute('SELECT password FROM users WHERE id = ?', (user_id,))
        current_hash = cursor.fetchone()[0]
        
        if self.verify_password(old_password, current_hash):
            new_hash = self.hash_password(new_password)
            cursor.execute('UPDATE users SET password = ? WHERE id = ?', (new_hash, user_id))
            self.db.commit()
            return True, "Password changed successfully"
        
        return False, "Current password is incorrect"
    
    def create_user(self, username, password, full_name, email, role):
        """Create new user (admin only)"""
        cursor = self.db.get_cursor()
        
        # Check if username exists
        cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
        if cursor.fetchone():
            return False, "Username already exists"
        
        hashed_password = self.hash_password(password)
        
        cursor.execute('''
            INSERT INTO users (username, password, full_name, email, role)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, hashed_password, full_name, email, role))
        
        self.db.commit()
        return True, "User created successfully"
    
    def get_all_users(self):
        """Get all users (admin only)"""
        cursor = self.db.get_cursor()
        cursor.execute('''
            SELECT id, username, full_name, email, role, is_active, 
                   created_date, last_login
            FROM users
            ORDER BY created_date DESC
        ''')
        return cursor.fetchall()
    
    def toggle_user_status(self, user_id):
        """Activate/deactivate user (admin only)"""
        cursor = self.db.get_cursor()
        cursor.execute('SELECT is_active FROM users WHERE id = ?', (user_id,))
        current = cursor.fetchone()
        
        if current:
            new_status = 0 if current[0] == 1 else 1
            cursor.execute('UPDATE users SET is_active = ? WHERE id = ?', (new_status, user_id))
            self.db.commit()
            return True, f"User status updated to {'active' if new_status == 1 else 'inactive'}"
        
        return False, "User not found"
    
    def delete_user(self, user_id):
        """Delete user (admin only)"""
        cursor = self.db.get_cursor()
        cursor.execute('DELETE FROM users WHERE id = ? AND role != "admin"', (user_id,))
        self.db.commit()
        return True, "User deleted successfully"
    
    def get_user_by_id(self, user_id):
        """Get user details by ID"""
        cursor = self.db.get_cursor()
        cursor.execute('''
            SELECT id, username, full_name, email, role, is_active, created_date, last_login
            FROM users
            WHERE id = ?
        ''', (user_id,))
        return cursor.fetchone()
    
    def get_current_user(self):
        """Return current logged in user"""
        return self.current_user
    
    def is_authenticated(self):
        """Check if user is logged in"""
        return self.current_user is not None
    
    def has_role(self, roles):
        """Check if user has required role"""
        if not self.current_user:
            return False
        
        if isinstance(roles, str):
            roles = [roles]
        
        return self.current_user['role'] in roles

# Global auth manager instance
auth_manager = AuthManager()