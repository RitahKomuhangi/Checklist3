from sqlalchemy import Column, Integer, String, Float, JSON, Text, Boolean, DateTime, ForeignKey, LargeBinary # Defines columns and their data types in the database table
from sqlalchemy.orm import relationship  # Used to define relationships between ORM models 
from database.database import Base  # Imports the declarative base from the database module
from typing import List, Optional 

# USER MANAGEMENT MODELS
# ORM Model representing a row in the "AdminUser" table
class Admin(Base):
     __tablename__ = "Administrator" # Table name in the database
     id = Column(Integer, primary_key=True, index=True) # Primary Key marks the id column as a unique identifier while index:True creates an index for faster searches
     first_name = Column(String)  # Adds a first name column that stores strings
     last_name = Column(String)  # Adds a last name column that stores strings
     email = Column(String, unique=True)  # Adds an email column that stores strings & ensures its unique
     password = Column(String)  # Adds a password column that stores strings 

# ORM Model representing a row in the "User" table
class User(Base):
    __tablename__ = "User" # Table name in the database

    # Primary identification
    id = Column(Integer, primary_key=True, index=True) # Primary Key marks the id column as a unique identifier while index.
    first_name = Column(String)  # Adds a first name column that stores strings
    last_name = Column(String)  # Adds a last name column that stores strings
    face_image = Column(LargeBinary, nullable=True)  # Stores saved face image bytes in the database



 