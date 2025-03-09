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
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length
from flask_wtf.csrf import CSRFProtect
from itsdangerous import URLSafeTimedSerializer
from flask_socketio import SocketIO
import os

app = Flask(__name__)

# Configuration for the main database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///Website/database/Username_Login.db'
app.config['SECRET_KEY'] = "wtfisthisproject"

# Configuration for the second database
app.config['SQLALCHEMY_BINDS'] = {
    'questgiver': 'sqlite:///Website/database/QuestGiver.db'
}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # Optional, to suppress warnings

socketio = SocketIO(app)
csrf = CSRFProtect(app)
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
SECRET_KEY = "wtfisthisproject"
serializer = URLSafeTimedSerializer(SECRET_KEY)

#if we import certain file then python is going to execute what is inside that file
from Website import routes
from Website import database
