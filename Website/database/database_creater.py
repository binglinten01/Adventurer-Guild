from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, Float
from sqlalchemy.orm import declarative_base, sessionmaker
from flask_wtf import FlaskForm
from flask_login import UserMixin
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError

db_url = "sqlite:///Website/database/Username_login.db"

engine = create_engine(db_url)

Base = declarative_base()

Session = sessionmaker(bind=engine)

session = Session()

class User(Base, UserMixin):
    __tablename__ = 'users' 
    id = Column(Integer, primary_key=True)
    email = Column(String(length=50), nullable = False, unique = True)
    username = Column(String(length=20), nullable = False, unique = True)
    password = Column(String(length=80), nullable = False)

class RegisterForm(FlaskForm):
    email = StringField(validators=[InputRequired(), Length(min=4, max=50)])
    username = StringField(validators=[InputRequired(), Length(min=4, max=20)])
    password = PasswordField(validators=[InputRequired(), Length(min=4, max=20 )])

    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    username = StringField(validators=[InputRequired(), Length(min=4, max=20)])
    password = PasswordField(validators=[InputRequired(), Length(min=4, max=20)])

    submit = SubmitField('Login')


Base.metadata.create_all(engine)

# Second database for QuestGiver
db_url_for_questGiver = "sqlite:///Website/database/QuestGiver.db"
engine_questgiver = create_engine(db_url_for_questGiver)
BaseQuestGiver = declarative_base()
SessionQuestGiver = sessionmaker(bind=engine_questgiver)
session_questgiver = SessionQuestGiver()

# Quest model
class Quest(BaseQuestGiver):
    __tablename__ = 'quest'
    id = Column(Integer, primary_key=True)  # Add a primary key
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)  # Corrected typo
    description = Column(String(length=100), nullable=False)

# Quest Provide Form
class QuestProvideForm(FlaskForm):
    latitude = StringField(validators=[InputRequired(), Length(min=4, max=20)])
    longitude = StringField(validators=[InputRequired(), Length(min=4, max=20)])  # Corrected typo
    description = StringField(validators=[InputRequired(), Length(min=1)])

    submit = SubmitField('Create Quest')

# Create tables for the second database
BaseQuestGiver.metadata.create_all(engine_questgiver)