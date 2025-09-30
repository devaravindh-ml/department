import os

# Base Directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Flask Secret Key (Crucial for session security)
# !!! REPLACE THIS WITH A REAL, LONG RANDOM STRING IN PRODUCTION !!!
SECRET_KEY = 'super_secret_rbac_project_key_for_testing'

# Database Configuration (Using SQLite)
DATABASE = os.path.join(BASE_DIR, 'database.db')

# Session Configuration (Storing sessions on the server filesystem)
SESSION_TYPE = 'filesystem'
SESSION_FILE_DIR = os.path.join(BASE_DIR, 'flask_session')
