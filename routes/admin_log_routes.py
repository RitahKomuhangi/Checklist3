from fastapi import APIRouter, Request, Form, Depends # Imports routing, request, form data, and dependency injection
from fastapi.responses import HTMLResponse, RedirectResponse # Imports HTML and redirect response classes
from fastapi.templating import Jinja2Templates # Imports Jinja2 template renderer
from sqlalchemy.orm import Session # Imports SQLAlchemy session type
from database.database import get_db, engine, Base # Imports DB session dependency, engine, and Base
from crud.admin_operation import AdminUserCRUD # Imports admin CRUD class
from schemas.schemas import Create_AdminUser # Imports admin creation schema
from config.pwd_handler import PWDHandler # Imports password handler with bcrypt and strength check
from pathlib import Path # Imports Path for reliable directory paths

Base.metadata.create_all(bind=engine) # Creates tables if they do not exist yet
router = APIRouter() # Creates router instance for admin routes

BASE_DIR = Path(__file__).resolve().parent.parent # Project root from routes/
templates = Jinja2Templates(directory=str(BASE_DIR / "templates")) # Points directly to project templates folder
acrud = AdminUserCRUD() # Creates instance of AdminUserCRUD

# Renders the admin login and registration page
@router.get("/", response_class=HTMLResponse) # GET / returns HTML page
def admin_page(request: Request, error: str = None, success: str = None):
    alert = None # Holds error alert message
    success_message = None # Holds success message

    if error == "missing_email": # Checks missing email error
        alert = "Email is required." # Sets error text
    elif error == "missing_password": # Checks missing password error
        alert = "Password is required." # Sets error text
    elif error == "weak_password": # Checks weak password error
        alert = "Password must be at least 8 characters with uppercase, lowercase, number, and symbol." # Sets error text
    elif error == "user_not_found": # Checks unknown admin error
        alert = "Admin not found." # Sets error text
    elif error == "incorrect_password": # Checks wrong password error
        alert = "Incorrect password." # Sets error text
    elif error == "missing_name": # Checks missing name error
        alert = "First and last name are required." # Sets error text
    elif error == "short_name": # Checks short name error
        alert = "Names must be at least 2 characters." # Sets error text
    elif error == "user_exists": # Checks duplicate email error
        alert = "Account with this email already exists." # Sets error text

    if success == "registered": # Checks registration success
        success_message = "Registered successfully. You can log in now." # Sets success text
    elif success == "logged_out": # Checks logout success
        success_message = "You have been logged out." # Sets success text

    return templates.TemplateResponse( # Renders admin.html with messages
    request=request, # Passes request object as keyword argument
    name="main.html", # Template file name inside templates directory
    context={ # Template context dictionary
        "alert": alert, # Passes error alert to template
        "success": success_message, # Passes success message to template
    })

# Handles admin login form submission
@router.post("/login", response_class=RedirectResponse) # POST /admin/login logs admin in
def admin_login(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    if not email: # Checks if email was submitted
        return RedirectResponse(url="/admin?error=missing_email", status_code=303) # Redirects with error
    if not password: # Checks if password was submitted
        return RedirectResponse(url="/admin?error=missing_password", status_code=303) # Redirects with error

    admin = acrud.get_admin_user_by_email(db, email) # Looks up admin by email
    if not admin: # Checks if admin exists
        return RedirectResponse(url="/admin?error=user_not_found", status_code=303) # Redirects if not found

    if not PWDHandler.verify_password(password, admin.password): # Checks password against stored bcrypt hash
        return RedirectResponse(url="/admin?error=incorrect_password", status_code=303) # Redirects if wrong password

    response = RedirectResponse(url="/UI", status_code=303) # Redirects to UI page after login
    response.set_cookie(key="admin_email", value=admin.email) # Stores admin email in simple cookie
    return response # Returns redirect response

# Handles admin registration form submission
@router.post("/register", response_class=RedirectResponse) # POST /admin/register creates new admin
def admin_register(first_name: str = Form(...), last_name: str = Form(...), email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    if not first_name or not last_name: # Checks if names are present
        return RedirectResponse(url="/main?error=missing_name", status_code=303) # Redirects if missing
    if len(first_name) < 2 or len(last_name) < 2: # Checks minimum name length
        return RedirectResponse(url="/main?error=short_name", status_code=303) # Redirects if too short
    if not password: # Checks if password was entered
        return RedirectResponse(url="/main?error=missing_password", status_code=303) # Redirects if missing password
    if not PWDHandler.validate_password_strength(password): # Checks password strength with PWDHandler
        return RedirectResponse(url="/main?error=weak_password", status_code=303) # Redirects if password is too weak

    existing = acrud.get_admin_user_by_email(db, email) # Checks if email is already registered
    if existing: # If admin already exists
        return RedirectResponse(url="/main?error=user_exists", status_code=303) # Redirects with error

    hashed_password = PWDHandler.hash_password(password) # Hashes user's chosen password with bcrypt
    new_admin = Create_AdminUser(first_name=first_name, last_name=last_name, email=email, password=hashed_password) # Builds schema object
    acrud.register_admin_user(db, new_admin) # Saves new admin to database

    return RedirectResponse(url="/main?success=registered", status_code=303) # Redirects to login page with success message

# Handles admin logout
@router.post("/logout", response_class=RedirectResponse) # POST /admin/logout logs admin out
def admin_logout():
    response = RedirectResponse(url="/main?success=logged_out", status_code=303) # Redirects back to admin page
    response.delete_cookie("admin_email") # Removes admin cookie
    return response # Returns redirect response