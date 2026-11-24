from sqlalchemy.orm import Session # Imports SQLAlchemy Session for DB operations, and loading strategies for relationships
from models.models import Admin, User # Imports all SQLAlchemy ORM models
from schemas.schemas import Create_AdminUser, CreateUser # Imports Pydantic schemas for request validation and response formatting

# ADMIN OPERATIONS
class AdminUserCRUD:
    # Function to register new admin user and add them to the pending users database with parameters: the active database session and user following the user Structure to validate the data
    def register_admin_user(self, db: Session, user: Create_AdminUser, request: Request = None):
        new_user = Admin(**user.model_dump()) # Creates new instance of User ORM Model. **user.model_dump() converts the Pydantic model into a dictionary of field names and values as ** operator unpacks them as arguments to the User constructor
        db.add(new_user) # Adds new user object to the current database session
        db.commit() # Commits the session to save the new user permanently to the database
        db.refresh(new_user) # Refreshes the new_user object to get any updates made by the database like adding the auto generated id
        return new_user # Returns newly created user instance with id

        # Function to get all Admin Users from the database with active database session as parameter
    def get_all_admin_users(self, db: Session):
        return db.query(Admin).all() # Queries the Table, retrieves all rows and returns them as a list of User Objects
    
    # Function to return a single admin user by email with active database session and user email as parameters
    def get_admin_user_by_email(self, db: Session,  email: str):
        return db.query(Admin).filter(Admin.email == email).first() # Queries the Admin Users Table filtering rows where the Email Column matches the input Email. first() returns the first matchin email or None if no match is found
    
    # Function to delete an admin user from the database identified by 'Email'
    def delete_admin_user(self, db: Session, email: str, request: Request = None):
        user = self.get_admin_user_by_email(db, email) # Retrieves the admin user by email to ensure they exist before attempting deletion
        
        # Proceeds with deletion if the admin_user exists in the database,
        if user:
            db.delete(user) # Marks the user for deletion in the current session
            db.commit() # Commits the transaction to remove the user from the database permanently
        return user  # Return the deleted user instance or None if the user was not found
    
        # Function to delete all admin users from the database
    def delete_admin_users(self, db: Session):
        users = self.get_all_admin_users(db) # Retrieves all admin users 
        # Proceeds with deletion 
        if users:
            for user in users:
                db.delete(user) # Deletes each admin user individually
            db.commit() # Commits the transaction to remove the admin users from the database permanently
        return users  # Returns list of deleted admin users or empty list
       
    # Function to confirm new password
    def confirm_password(self, db: Session, password: str, email: str):
        user = self.get_admin_user_by_email(db, email) # Fetches the admin user from database using the provided email

        if not user:
            return None # Raises an excpetion it admin user isnt found
        
        verify_pwd = PWDHandler.verify_password(password, user.password)
        if not verify_pwd:
            return None   # Raises an exception if passwords mismatch
            
        return user # Returns the updated User or None if none was found

# USER OPERATIONS
class UserCRUD:
    # Function to register new user and add them to the pending users databse with parameters: the active database session and user following the user Structure to validate the data
    def create_user(self, db: Session, user: CreateUser, request: Request = None):

        user_data = user.model_dump() # Creates new user
        new_user = User(**user_data)  # Creates new instance of User ORM Model. **user.model_dump() converts the Pydantic model into a dictionary of fields ** operator unpacks them as arguments to the User constructor

        db.add(new_user) # Adds new user object to the current database session
        db.commit() # Commits the session to save the new user permanently to the database
        db.refresh(new_user) # Refreshes the new_user object to get any updates made by the database like adding the auto generated id

        return new_user # Returns newly created user instance with id

    # Function to return a single user by last name with active database session and user email as parameters
    def get_user_by_last_name(self, db: Session,  last_name: str):
        return db.query(User).filter(User.last_name == last_name).first() # Queries the Users Table filtering rows where the Last Name Column matches the input First Name. first() returns the first matching user  or None if no match is found
    
    # Function to get all users from the database with active database session as parameter
    def get_all_users(self, db: Session):
        query = db.query(User)
        return query.all() # Queries the Table, retrieves all rows and returns them as a list of User Objects then sorts the data
    
    # Function to delete a  user from the database identified by 'Last name'
    def delete_user(self, db: Session, last_name: str, request: Request = None):
        user = self.get_user_by_last_name(db, last_name) # Retrieves the user by last name to ensure they exists before attempting deletion
        
        # Proceeds with deletion if the user exists in the database,
        if user:
            db.delete(user) # Marks the user for deletion in the current session
            db.commit() # Commit the transaction to remove the user from the database permanently

        return user  # Return the deleted user instance or None if the user was not found
    