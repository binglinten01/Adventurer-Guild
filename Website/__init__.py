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

csrf = CSRFProtect(app)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
socketio = SocketIO(app)
SECRET_KEY = "wtfisthisproject"
serializer = URLSafeTimedSerializer(SECRET_KEY)

# Import routes and database after initializing app
from Website import routes
from Website import database
