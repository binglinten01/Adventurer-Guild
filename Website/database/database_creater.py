from sqlalchemy import Column, Integer, String, Boolean, create_engine, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from flask_wtf import FlaskForm
from flask_login import UserMixin
from wtforms import StringField, PasswordField, SubmitField, BooleanField
from wtforms.validators import InputRequired, Length, ValidationError
from datetime import datetime
db_url = "sqlite:///Website/database/username_login.db"

engine = create_engine(db_url)

Base = declarative_base()

Session = sessionmaker(bind=engine)

session = Session()

# create a User class that can be imported to create data inside the table
# class User(Base):
#     __tablename__ = 'users'

#     id = Column(Integer, primary_key=True)
#     name = Column(String)
#     age = Column(Integer)


class User(Base, UserMixin):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    email = Column(String(length=50), nullable=False, unique=True)
    username = Column(String(length=20), nullable=False, unique=True)
    password = Column(String(length=80), nullable=False)
    is_verified = Column(Boolean, default=False)

class RegisterForm(FlaskForm):
    email = StringField(validators=[InputRequired(), Length(min=4, max=50)])
    username = StringField(validators=[InputRequired(), Length(min=4, max=20)])
    password = PasswordField(validators=[InputRequired(), Length(min=4, max=20 )])

    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    username = StringField(validators=[InputRequired(), Length(min=4, max=20)])
    password = PasswordField(validators=[InputRequired(), Length(min=0, max=20)])
    remember_password = BooleanField('Remember Me')
    submit = SubmitField('Login')

class ResetPasswordForm(FlaskForm):
    password = PasswordField(validators=[InputRequired(), Length(min=4, max=20)])
    submit = SubmitField('Reset Password')

class ForgotPasswordForm(FlaskForm):
    email = StringField(validators=[InputRequired(), Length(min=4, max=50)])
    submit = SubmitField('Send Reset Email')

class ChatMessage(Base):
    __tablename__ = 'chat_messages'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    username = Column(String(length=20), nullable=False)
    message = Column(String(length=500), nullable=False)
    timestamp = Column(String(length=50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(engine)