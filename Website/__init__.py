import os
from dotenv import load_dotenv
from itsdangerous import URLSafeTimedSerializer
# Load environment variables from .env file
load_dotenv()

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_wtf import FlaskForm
from flask_login import UserMixin
from flask_wtf.csrf import CSRFProtect
from flask_socketio import SocketIO
# Change this line:
from flask_session import Session  # Import Flask-Session

# To this:
from flask_session import Session as FlaskSession  # Import Flask-Session with alias
import os

app = Flask(__name__)

# Configuration for the main database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/Username_Login.db'
app.config['SECRET_KEY'] = "wtfisthisproject"

# Configuration for the second database
app.config['SQLALCHEMY_BINDS'] = {
    'questgiver': 'sqlite:///database/QuestGiver.db'
}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Optional, to suppress warnings

app.config["MAIL_SERVER"] = "smtp.gmail.com"
app.config["MAIL_PORT"] = 587
app.config["MAIL_USE_TLS"] = True
app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")  # Load from environment
app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
app.config["MAIL_DEFAULT_SENDER"] = os.getenv("MAIL_DEFAULT_SENDER", "default@example.com")

# 🛠️ Fix: Enable Flask session persistence
app.config['SESSION_TYPE'] = 'filesystem'  # Store session data in a secure way
app.config['SESSION_PERMANENT'] = False  # Sessions should expire after browser close
app.config['SESSION_FILE_DIR'] = "./flask_session"  # Optional: specify session directory
app.config['SESSION_USE_SIGNER'] = True  # Secure session cookies
app.config['SESSION_KEY_PREFIX'] = 'oauth_'  # Prefix for stored session keys
Session(app)  # Initialize Flask-Session

# Enable CSRF protection
csrf = CSRFProtect(app)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
socketio = SocketIO(app)
SECRET_KEY = "wtfisthisproject"
serializer = URLSafeTimedSerializer(SECRET_KEY)

# Import routes and database after initializing app
from Website import routes
from Website import database
