from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine
from sqlalchemy.orm import declarative_base

db_url = "sqlite:///username_login.db"

engine = create_engine(db_url)

Base = declarative_base()

# create a User class that can be imported to create data inside the table
# class User(Base):
#     __tablename__ = 'users'
    
#     id = Column(Integer, primary_key=True)
#     name = Column(String)
#     age = Column(Integer)


class Username_login(Base):
    __tablename__ = 'users'
    name = Column(String(length=30), nullable = False, unique = True)
    id = Column(Integer, primary_key=True)
    age = Column(Integer)


Base.metadata.create_all(engine)