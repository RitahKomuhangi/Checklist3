from sqlalchemy import create_engine, text # create_engine function creates the connection to interact with the database
from sqlalchemy.orm import sessionmaker, declarative_base # sessionmaker creates session objects which we use to interact with the database such as add, query, update, delete whilce declarative_base allows class definitions that map to databse tables
from dotenv import load_dotenv # Loads secrets from .env.
import os # Accesses the environment variables.

load_dotenv()# Loads enviroment variables from .env file to retrieve sensitive data securely

DATABASE_URL = os.getenv("DATABASE_URL") # Initializes & Fetches Database URL's
uri = os.getenv("uri")

engine = None

# Tries to connect to the cloud first
try:
    engine = create_engine(DATABASE_URL, echo=True, future=True)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1")) # Tests if database works before it connects to it
    print("Connected to Supabase")
except Exception as e:
    print(f"Supabase connection failed: {e}")

# Creates database engine using SQLite
SessionLocal = sessionmaker(bind=engine, autoflush=False) # Creates a class called SessionLocal that creates database sessions like add(), delete() etc. autoflush ensures changes wont be automatically flushed to the DB until committed
Base = declarative_base() # Base class for ORM model classes from which ever model will inherit from

# Dependency function that creates and provides a new database session for each request
def get_db():
    if not SessionLocal:
        raise RuntimeError("No database connection available.")
    db = SessionLocal() # Creates a new database session
    try:
        yield db # Makes the session available to the route
    finally:
        db.close() # Ensures the session is closed after the request