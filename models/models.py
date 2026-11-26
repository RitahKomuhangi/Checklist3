from sqlalchemy import Column, Integer, String, Float, JSON, Text, Boolean, DateTime, ForeignKey, LargeBinary # Defines columns and their data types in the database table
from sqlalchemy.orm import relationship  # Used to define relationships between ORM models 
from database.database import Base  # Imports the declarative base from the database module
from datetime import datetime # imports datetime to handle date & time fields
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


# HIERACHY MODELS    
# ORM Model representing a row in the "Seasons" table
class Season(Base):
    __tablename__ = "Seasons" # Table name in the database

    id = Column(Integer, primary_key=True, index=True) # Primary Key marks the id column as a unique identifier while index:True creates an index for faster searches
    name = Column(String, nullable=False, unique=True)  # Adds a Main Name column that stores strings and is required
    
    # One-to-many relationship with Day & Activities
    days = relationship("Day", back_populates="season", cascade="all, delete-orphan", single_parent=True) # Relationship back to the season
    activities = relationship("Activity", back_populates="season", cascade="all, delete-orphan", single_parent=True) # Relationship back to the season

# ORM Model representing a row in the "Days" table
class Day(Base):
    __tablename__ = "Days" # Table name in the database

    id = Column(Integer, primary_key=True, index=True) # Primary Key marks the id column as a unique identifier while index:True creates an index for faster searches
    name = Column(String, nullable=False, unique=True)  # Adds a Main Name column that stores strings and is required
    description = Column(String, nullable=True) # Adds an optional description
    season_id = Column(Integer, ForeignKey("Seasons.id"), nullable=False) # Foreign key to Seasons

    @property
    def season_name(self):
        return self.season.name if self.season else None
   
    # Relationships
    activities = relationship("Activity", back_populates="season", cascade="all, delete-orphan", single_parent=True) # Relationship back to the season
    season = relationship("Season", back_populates="days") # Relationship with days
   
# ORM Model representing a row in the "Activities" table
class Activity(Base):
    __tablename__ = "Activities" # Table name in the database

    id = Column(Integer, primary_key=True, index=True) # Primary Key marks the id column as a unique identifier while index:True creates an index for faster searches
    name = Column(String, nullable=False)  # Adds a Main Name column that stores strings and is required
    season_id = Column(Integer, ForeignKey("Seasons.id"), nullable=False) # Foreign key to Seasons
    day_id = Column(Integer, ForeignKey("Days.id"), nullable=False) # Links to the Days
    
    @property
    def season_name(self):
        return self.season.name if self.season else None

    @property
    def day_name(self):
        return self.day.name if self.day else None

    # Many-to-one relationships to parent category
    days = relationship("Day", back_populates="season", cascade="all, delete-orphan", single_parent=True) # Relationship back to the season
    season = relationship("Season", back_populates="days") # Relationship with days
