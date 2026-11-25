from fastapi import APIRouter, HTTPException, Depends, Body, Form, Request # Imports APIRouter to create a modular group of API Routes, HTTPException for raising HTTP error responses
from sqlalchemy.orm import Session # Imports SQLAlchemy ORM database Session class for querying data
from database.database import get_db, engine, Base # Imports database configurations & dependency function to provide a database session for each request
from crud.user_operations import UserCRUD # Imports CRUD operations for database interaction
from schemas.schemas import CreateUser, ReadUser # Imports schema models for request validation and response serialization
from typing import List # Imports typing for Type hinting support

# Initializes CRUD operation classes
Base.metadata.create_all(bind=engine) # Creates all database tables based on the models if not yet present
router = APIRouter() # Router configuration for administrative endpoints

ucrud = UserCRUD() # Initializes UserCRUD class instance to perform DB Operations

# USER MANAGEMENT ROUTES
# Route to get all users from the database
@router.get("/users", response_model=list[ReadUser])  # GET /users/ returns a list of users
def get_all_users(db: Session = Depends(get_db)): # Injects DB Session dependency
    try: 
        return ucrud.get_all_users(db) # Calls Crud function to retrieve all users and returns them as a list
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# Route to form a new user in the database
@router.post("/register", response_model=ReadUser) # POST /register/ with reponse using pydantic chema
def register_user(new_user: CreateUser, db: Session = Depends(get_db)): # Injects Db Session dependency
    exisiting = ucrud.get_user_by_last_name(db, new_user.last_name) # Checks if user already exists
    if exisiting:
        raise HTTPException(status_code=400, detail="User already exists") # Prevents Duplicates
    try:
        return ucrud.create_user(db, new_user) # Calls crud function to add a new question and return it
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))  # Handles any unexpected database or logic errors
    
# Route to delete a user identified by last name
@router.delete("/user/{last_name}", response_model=ReadUser) # DELETE /user/{last_name} removes a user 
def delete_user(last_name: str, db: Session = Depends(get_db)): 
    deleted_user = ucrud.delete_user(db, last_name)  # Calls CRUD delete function that finds and deletes user using last_name
    if not deleted_user:
        raise HTTPException(status_code=404, detail="User not found for deletion") # Raises error if user isnt found
    return deleted_user # Returns the deleted user
