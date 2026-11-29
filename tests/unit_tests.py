import pytest # Imports pytest framework for running unit tests
from fastapi.testclient import TestClient # Imports TestClient to simulate HTTP requests to FastAPI
from sqlalchemy import create_engine # Imports create_engine to set up a test database connection
from sqlalchemy.orm import sessionmaker # Imports sessionmaker to create test database sessions
from sqlalchemy.pool import StaticPool # Keeps the in-memory SQLite database alive across connections

from app.main import app # Imports the main FastAPI application instance
from database.database import Base, get_db # Imports declarative Base and database session dependency
from config.pwd_handler import PWDHandler # Imports password handler for hashing and validation tests
from schemas.schemas import CreateSeason, CreateDay, CreateActivity, Create_AdminUser # Imports Pydantic schemas for creating test records
from crud.activity_operations import SeasonCRUD, DayCRUD, ActivityCRUD # Imports CRUD classes for Season, Day, and Activity
from crud.admin_operation import AdminUserCRUD # Imports CRUD class for Admin users

# TEST DATABASE SETUP
SQLALCHEMY_TEST_DATABASE_URL = "sqlite://" # Uses a temporary in-memory SQLite database for testing

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, # Connects engine to in-memory SQLite
    connect_args={"check_same_thread": False}, # Allows SQLite to work across FastAPI test threads
    poolclass=StaticPool, # Reuses the same in-memory connection so tables stay intact during a test
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) # Creates test session factory

# Fixture that builds fresh database tables before each test and cleans them up after
@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine) # Creates all tables in the test database
    db = TestingSessionLocal() # Opens a new test database session
    try:
        yield db # Gives the database session to the test function
    finally:
        db.close() # Closes the session after the test finishes
        Base.metadata.drop_all(bind=engine) # Drops all tables so the next test starts clean

# Fixture that overrides get_db in FastAPI so routes use the test database
@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db(): # Replacement dependency that returns the test DB session
        try:
            yield db_session # Provides test DB session to route
        finally:
            pass # Cleanup is handled by the db_session fixture

    app.dependency_overrides[get_db] = override_get_db # Swaps real DB dependency with test DB dependency
    with TestClient(app) as test_client: # Starts FastAPI TestClient
        yield test_client # Gives test client to the test function
    app.dependency_overrides.clear() # Resets dependency overrides after test finishes


# PASSWORD HANDLER TESTS
class TestPWDHandler:
    # Tests that a strong password passes validation
    def test_validate_password_strength_valid(self):
        assert PWDHandler.validate_password_strength("StrongPass1!") is True # Expects True for valid password

    # Tests that weak passwords fail validation
    @pytest.mark.parametrize("weak_pwd", [
        "Short1!",          # Fails because length is under 8 characters
        "alllowercase1!",   # Fails because there is no uppercase letter
        "ALLUPPERCASE1!",   # Fails because there is no lowercase letter
        "NoNumbersHere!",   # Fails because there is no number
        "NoSymbols1234",    # Fails because there is no special symbol
    ])
    def test_validate_password_strength_invalid(self, weak_pwd):
        assert PWDHandler.validate_password_strength(weak_pwd) is False # Expects False for weak passwords

    # Tests hashing a password and verifying both right and wrong attempts
    def test_hash_and_verify_password(self):
        plain = "RyderAdmin2026!" # Sample plain text password
        hashed = PWDHandler.hash_password(plain) # Hashes the password with bcrypt
        assert hashed != plain # Confirms stored hash is not plain text
        assert PWDHandler.verify_password(plain, hashed) is True # Confirms matching password returns True
        assert PWDHandler.verify_password("WrongPassword1!", hashed) is False # Confirms wrong password returns False


# ADMIN CRUD TESTS
class TestAdminCRUD:
    # Tests registering, finding, and deleting an Admin user
    def test_admin_crud_operations(self, db_session):
        acrud = AdminUserCRUD() # Creates AdminUserCRUD instance
        hashed = PWDHandler.hash_password("SecurePass1!") # Hashes test password
        admin = acrud.register_admin_user(
            db_session,
            Create_AdminUser(
                first_name="Ritah", # Admin first name
                last_name="Komuhangi", # Admin last name
                email="ritah@example.com", # Admin email
                password=hashed, # Hashed password
            ),
        )
        assert admin.id is not None # Checks that Admin was saved with an ID

        fetched = acrud.get_admin_user_by_email(db_session, "ritah@example.com") # Looks up Admin by email
        assert fetched.first_name == "Ritah" # Confirms right Admin was returned

        deleted = acrud.delete_admin_user(db_session, "ritah@example.com") # Deletes Admin by email
        assert deleted is not None # Confirms deletion succeeded
        assert acrud.get_all_admin_users(db_session) == [] # Confirms Admin table is now empty
