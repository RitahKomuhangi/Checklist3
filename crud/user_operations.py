from sqlalchemy.orm import Session # Imports SQLAlchemy Session for DB operations, and loading strategies for relationships
from models.models import Admin, User # Imports all SQLAlchemy ORM models
from schemas.schemas import CreateUser # Imports Pydantic schemas for request validation and response formatting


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

    # Function to save a face image for an existing user by last name
    def save_face(self, db: Session, last_name: str, face_bytes: bytes):
        user = self.get_user_by_last_name(db, last_name) # Finds the user by last name
        if not user:
            return None # Returns None if user does not exist
        user.face_image = face_bytes # Saves face image bytes on the user row
        db.commit() # Commits the change to the database
        db.refresh(user) # Refreshes the user object with updated data
        return user # Returns updated user

    # Function to get all users who have a saved face image
    def get_users_with_face(self, db: Session):
        return db.query(User).filter(User.face_image != None).all() # Returns all users with face_image set