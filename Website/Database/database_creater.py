from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from flask_wtf import FlaskForm
from flask_login import UserMixin
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Length, ValidationError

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
    name = Column(String(length=20), nullable = False, unique = True)
    password = Column(String(length=80), nullable = False)

class RegisterForm(FlaskForm):
    name = StringField(validators=[InputRequired(), Length(min=4, max=20)],
        render_kw={"placeholder": "Username"})
    password = PasswordField(validators=[InputRequired(), Length(min=4, max=20 )],
        render_kw={"placeholder": "Password"})

    submit = SubmitField('Register')

    def validate_name(self, name):
        user_object = session.query(User).filter_by(name=name.data).first()
        if user_object:
            raise ValidationError("Username already exists")

class LoginForm(FlaskForm):
    name = StringField(validators=[InputRequired(), Length(min=4, max=20)],
        render_kw={"placeholder": "Username"})
    password = PasswordField(validators=[InputRequired(), Length(min=4, max=20)],
        render_kw={"placeholder": "Password"})

    submit = SubmitField('Login')



Base.metadata.create_all(engine)
