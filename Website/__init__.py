import os
from dotenv import load_dotenv
from itsdangerous import URLSafeTimedSerializer
# Load environment variables from .env file
load_dotenv()

# this file __init__ will run first on our program so when we import from Website in other direction it will import from this file
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from flask_socketio import SocketIO

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/Username_Login.db'
app.config['SECRET_KEY'] = "wtfisthisproject"
csrf = CSRFProtect(app)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
socketio = SocketIO(app)
SECRET_KEY = "wtfisthisproject"
serializer = URLSafeTimedSerializer(SECRET_KEY)

#if we import certain file then python is going to execute what is inside that file
from Website import routes
from Website import database
