from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from flask_session import Session
from backend.auth_handler import authenticate_user, role_required, init_db
from backend.config import SECRET_KEY, SESSION_TYPE, SESSION_FILE_DIR

# --- 1. App Setup ---
app = Flask(__name__, template_folder='templates', static_folder='static')
# Load configurations from the backend.config file
app.config.from_object('backend.config') 
Session(app)

# Initialize the database and create the test users when the app starts
with app.app_context():
    init_db()

# --- 2. Routes and Controllers ---

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    """Renders login form (GET) or processes credentials (POST)."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        role = authenticate_user(username, password)

        if role:
            flash(f'Login successful! Welcome, {role.capitalize()}.', 'success')
            if role == 'student':
                return redirect(url_for('student_dashboard'))
            elif role == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            elif role == 'admin':
                return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password.', 'error')
            return redirect(url_for('login'))
            
    # If GET request or failed POST, render the login page
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Clears the session and logs the user out."""
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

# --- 3. Role-Specific Dashboards (Protected by role_required) ---

# Student's view (Limited to viewing attendance)
@app.route('/student')
# Allows students, teachers, AND admins to view this page (read access)
@role_required(['student', 'teacher', 'admin']) 
def student_dashboard():
    return render_template('student_dashboard.html')

# Teacher's view (Full rights for their classes)
@app.route('/teacher')
# Only Teachers and Admins have access to teaching/editing tools
@role_required(['teacher', 'admin']) 
def teacher_dashboard():
    return render_template('teacher_dashboard.html')

# Admin's view (Full system rights)
@app.route('/admin')
# Only Admins have access to system management
@role_required(['admin']) 
def admin_dashboard():
    return render_template('admin_dashboard.html')

# Access Denied Page
@app.route('/access_denied')
def access_denied():
    return render_template('access_denied.html')

# --- 4. Run App ---
if __name__ == '__main__':
    # Running in debug mode for development
    app.run(debug=True)
