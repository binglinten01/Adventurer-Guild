from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine
from sqlalchemy.orm import declarative_base
from flask_login import UserMixin
# from flask_wtf import wtforms, FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField
from wtforms.validators import InputRequired, Length, ValidationError

db_url = "sqlite:///username_login.db"

engine = create_engine(db_url)

Base = declarative_base()

# create a User class that can be imported to create data inside the table
# class User(Base):
#     __tablename__ = 'users'

#     id = Column(Integer, primary_key=True)
#     name = Column(String)
#     age = Column(Integer)


class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(length=20), nullable = False, unique = True)
    password = Column(String(length=80), nullable = False)

# class Register(Base):
#     name = StringField(validators=[InputRequired(), Length(min=4, max=20)],
#         render_kw={"placeholder": "Username"})
#     password = PasswordField(validators=[InputRequired(), Length(min=4, max=20)],
#         render_kw={"placeholder": "Password"})

#     submit = SubmitField('Register')

#     def validate_name(self, name):
#         user_object = User.query.filter_by(name=name.data).first()
#         if user_object:
#             raise ValidationError("Username already exists")

# class Login(Base):
#     name = StringField(validators=[InputRequired(), Length(min=4, max=20)],
#         render_kw={"placeholder": "Username"})
#     password = PasswordField(validators=[InputRequired(), Length(min=4, max=20)],
#         render_kw={"placeholder": "Password"})

    submit = SubmitField('Login')



Base.metadata.create_all(engine)
