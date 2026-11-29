from fastapi import APIRouter, HTTPException, Depends, Body, Form, Request # Imports APIRouter to create a modular group of API Routes, HTTPException for raising HTTP error responses
from sqlalchemy.orm import Session # Imports SQLAlchemy ORM database Session class for querying data
from database.database import get_db, engine, Base # Imports database configurations & dependency function to provide a database session for each request
from crud.admin_operation import AdminUserCRUD # Imports CRUD operations for database interaction
from schemas.schemas import AdminUser, Create_AdminUser, Read_Adminuser # Imports schema models for request validation and response serialization
from typing import List # Imports typing for Type hinting support
from config.pwd_handler import PWDHandler # Imports password handler for hashing and strength check

# Initializes CRUD operation classes
Base.metadata.create_all(bind=engine) # Creates all database tables based on the models if not yet present
router = APIRouter() # Router configuration for administrative endpoints

acrud = AdminUserCRUD() # Initializes AdminUserCRUD class instance to perform DB Operations

# ADMIN USER ROUTES
# Route to get all users from the database
@router.get("/admin_users", response_model=List[Read_Adminuser]) # GET /admin_users/ returns a list of all users
def get_admin_users(db: Session = Depends(get_db)): # Injects DB Session dependency
    try:
        return acrud.get_all_admin_users(db) # Calls Crud function to retrieve all admin users and returns them as a list
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500
                                       
# Route to create a new admin user in the database
@router.post("/admin_user", response_model=Read_Adminuser) # POST /admin/admin_user creates admin via JSON/Swagger
def register_admin_user(new_user: Create_AdminUser, db: Session = Depends(get_db)): # Accepts first_name, last_name, email, password
    existing = acrud.get_admin_user_by_email(db, new_user.email) # Checks if admin email already exists
    if existing: # Prevents duplicate email accounts
        raise HTTPException(status_code=400, detail="User Account already exists") # Returns 400 error in Swagger/API

    if not PWDHandler.validate_password_strength(new_user.password): # Checks password strength rules
        raise HTTPException(status_code=400, detail="Password is too weak") # Returns 400 error if weak

    user_with_hash = Create_AdminUser( # Builds copy with hashed password
        first_name=new_user.first_name, # Keeps first name
        last_name=new_user.last_name, # Keeps last name
        email=new_user.email, # Keeps email
        password=PWDHandler.hash_password(new_user.password), # Replaces plain password with bcrypt hash
    )
    return acrud.register_admin_user(db, user_with_hash) # Saves admin to DB and returns Read_Adminuserr(e))  # Handles any unexpected database or logic errors

# Route to delete an admin user identified by email
@router.delete("/admin_user/{email}", response_model=AdminUser) # DELETE /admin_user/{email} removes an admin user 
def delete_admin_user(email: str, db: Session = Depends(get_db)): 
    deleted_user = acrud.delete_admin_user(db, email)  # Calls CRUD delete function that finds and deletes admin user using email
    if not deleted_user:
        raise HTTPException(status_code=404, detail="User not found for deletion") # Raises error if admin user isnt found
    return deleted_user # Returns the deleted user

# Route to delete all admin users 
@router.delete("/admin_users", response_model=List[AdminUser]) # DELETE /admin_users removes all admin users 
def delete_all_admin_users(db: Session = Depends(get_db)): 
    deleted_users = acrud.delete_admin_users(db)  # Calls CRUD delete function deletes all admin users
    if not deleted_users:
        raise HTTPException(status_code=404, detail="Users arent found for deletion") # Raises error if users aren't found
    return deleted_users # Returns the deleted user

