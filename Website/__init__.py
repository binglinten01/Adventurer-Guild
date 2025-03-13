# # this file __init__ will run first on our program so when we import fom Website in other direction it will import from this file
# from flask import Flask
# from flask_sqlalchemy import SQLAlchemy
# from flask_bcrypt import Bcrypt
# from flask_wtf.csrf import CSRFProtect
# app = Flask(__name__)
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/Username_Login.db'
# app.config['SECRET_KEY'] = "wtfisthisproject"
# csrf = CSRFProtect(app)
# db = SQLAlchemy(app)
# bcrypt = Bcrypt(app)

# # Configuration for the second database
# app.config['SQLALCHEMY_BINDS'] ='sqlite:///database/QuestGiver.db'

# db2 = SQLAlchemy(app)

# #if we import certain file then python is going to execute what is inside that file
# from Website import routes
# from Website import database


from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_wtf import FlaskForm
from flask_login import UserMixin
from flask_wtf.csrf import CSRFProtect
from flask_session import Session  # Import Flask-Session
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

# Import routes and database after initializing app
from Website import routes
from Website import database