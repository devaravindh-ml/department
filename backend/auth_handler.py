import sqlite3
import os
from flask import session, redirect, url_for, flash
from functools import wraps
from .config import DATABASE

# --- Database Initialization (Creates table and test users) ---
def init_db():
    """Initializes the SQLite database and inserts test user data."""
    # Ensure the directory exists for the database file
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Create the users table with the essential 'role' column
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, 
            role TEXT NOT NULL
        )
    ''')
    # NOTE: In a real application, 'password' MUST be replaced by a secure hash (e.g., using werkzeug.security).
    
    # Add dummy users for testing the RBAC system: (username, password, role)
    dummy_users = [
        ('student1', 'pass123', 'student'),
        ('teacher1', 'pass123', 'teacher'),
        ('admin1', 'pass123', 'admin')
    ]
    for user in dummy_users:
        try:
            # Insert users only if they don't already exist
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", user)
        except sqlite3.IntegrityError:
            pass 
            
    conn.commit()
    conn.close()

# --- Authentication Logic ---
def authenticate_user(username, password):
    """Checks credentials against the database and stores role in session on success."""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    # Simple, insecure check for demonstration
    cursor.execute("SELECT id, role FROM users WHERE username = ? AND password = ?", (username, password))
    user_data = cursor.fetchone()
    conn.close()

    if user_data:
        # Store essential user info and role in the secure session
        session['user_id'] = user_data[0]
        session['role'] = user_data[1]
        return user_data[1] # Return the role for easy redirection
    return None

# --- Role-Based Access Control Decorator ---
def role_required(allowed_roles):
    """
    Decorator function to enforce access control based on user role.
    If the user's session role is not in the allowed_roles list, they are redirected.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Check if the user is logged in
            if 'role' not in session:
                flash('Please log in to access this page.', 'error')
                return redirect(url_for('login'))
            
            user_role = session['role']
            
            # The core RBAC check
            if user_role not in allowed_roles:
                # User is logged in but lacks the permission for this specific page
                flash('Access Denied. You do not have the required permissions.', 'error')
                return redirect(url_for('access_denied'))
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator
