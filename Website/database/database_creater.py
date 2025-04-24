from sqlalchemy import Column, Integer, String, Float, create_engine, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker
from flask_wtf import FlaskForm
from flask_login import UserMixin
from wtforms import StringField, PasswordField, SubmitField, FloatField, BooleanField
from wtforms.validators import InputRequired, Length
from datetime import datetime
# Add these imports at the top of the file
from wtforms import FileField
from flask_wtf.file import FileField, FileAllowed
from sqlalchemy.orm import relationship
from wtforms.validators import DataRequired, Email, EqualTo
# Import db from Website package
from Website import db


# User Authentication Database
db_url = "sqlite:///Website/database/Username_login.db"
engine = create_engine(db_url)
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    email = Column(String(length=50), nullable=False, unique=True)
    username = Column(String(length=20), nullable=False, unique=True)
    password = Column(String(length=80), nullable=False)
    is_verified = Column(Boolean, default=False)
    two_fa_auth = Column(Boolean, default=True)
    avatar = Column(String(length=200), nullable=True)  # Add this line
    current_quest_id = Column(Integer, nullable=True)
    balance = Column(Float, default=0.0)
    earned = Column(Float, default=0.0)
    quests_completed = Column(Integer, default=0)
    quests_created = Column(Integer, default=0)
    quests_accepted = Column(Integer, default=0)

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

class ProfileForm(FlaskForm):
    fullname = StringField("Full Name", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])

class SecurityForm(FlaskForm):
    current_password = PasswordField("Current Password", validators=[DataRequired()])
    new_password = PasswordField("New Password", validators=[DataRequired()])
    confirm_password = PasswordField("Confirm New Password", validators=[
        DataRequired(), EqualTo('new_password', message="Passwords must match.")
    ])

class AvatarUploadForm(FlaskForm):
    avatar = FileField("Upload Avatar", validators=[DataRequired()])

# Add this line after Base.metadata.create_all(engine)
# Uncomment this line to drop and recreate all tables (WARNING: DELETES ALL DATA)
# Base.metadata.drop_all(engine)

class TwoFAForm(FlaskForm):
    otp = StringField(validators=[InputRequired(), Length(min=6, max=6)])
    submit = SubmitField('Verify Code')

Base.metadata.create_all(engine)

# Quest Giver Database
db_url_quest = "sqlite:///Website/database/QuestGiver.db"
engine_quest = create_engine(db_url_quest)
BaseQuest = declarative_base()
SessionQuest = sessionmaker(bind=engine_quest)
session_quest = SessionQuest()

class Quest(BaseQuest):
    __tablename__ = 'quest'
    id = Column(Integer, primary_key=True)
    created_by = Column(String(100), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    description = Column(String(100), nullable=False)  # Keep only one definition
    job_name = Column(String(100), nullable=False)  # Keep only one definition
    salary = Column(Float, nullable=False)
    assigned_to = Column(String(50), default=False)

class QuestProvideForm(FlaskForm):
    latitude = FloatField(validators=[InputRequired()])
    longitude = FloatField(validators=[InputRequired()])
    description = StringField(validators=[InputRequired(), Length(min=1)])
    job_name = StringField(validators=[InputRequired(), Length(min=1)])
    salary = FloatField(validators=[InputRequired()])
    submit = SubmitField('Create Quest')

BaseQuest.metadata.create_all(engine_quest)

# Add this to your existing forms in database_creater.py

class AvatarUploadForm(FlaskForm):
    avatar = FileField('Upload Avatar', validators=[
        FileAllowed(['jpg', 'png', 'jpeg', 'gif'], 'Images only!')
    ])
    submit = SubmitField('Upload')


# Chat Database
db_url_chat = "sqlite:///Website/database/Chat.db"
engine_chat = create_engine(db_url_chat)
BaseChat = declarative_base()
SessionChat = sessionmaker(bind=engine_chat)
session_chat = SessionChat()

class ChatMessage(BaseChat):
    __tablename__ = 'chat_messages'
    id = Column(Integer, primary_key=True)
    sender = Column(String(50), nullable=False)
    receiver = Column(String(50), nullable=True)  # Null for global messages
    message = Column(String(500), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

BaseChat.metadata.create_all(engine_chat)

class ChatForm(FlaskForm):
    message = StringField("Message", validators=[DataRequired(), Length(max=500)])
    submit = SubmitField('Send')


class SessionChat(FlaskForm):
    __tablename__ = 'session_chats'
    id = Column(Integer, primary_key=True)
    session_id = Column(String(50), unique=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    created_at = Column(DateTime, default=datetime.utcnow)