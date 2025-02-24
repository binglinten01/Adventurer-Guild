# this file __init__ will run first on our program so when we import from Website in other direction it will import from this file
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///Database/Username_Login.db'
db = SQLAlchemy(app)

#if we import certain file then python is going to execute what is inside that file
from Website import routes
from Website import database
