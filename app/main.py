from fastapi import FastAPI, Request # Imports FastAPI class to create the main app instance
from routes.admin_routes import router as admin_router # Imports Admin router instance from the admin_routes module and renames it as admin_router
from routes.user_routes import router as user_router # Imports User router instance from the user_routes module and renames it as user_router
from fastapi.templating import Jinja2Templates  # Imports Jinja2 template support
from fastapi.staticfiles import StaticFiles # Serves Static Files Like CSS, JS & Images
from fastapi.middleware.wsgi import WSGIMiddleware # Imports WSGI adapter to mount WSGI apps inside FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse  # For returning HTML content in the welcome route
from pathlib import Path # Provides object-oriented file system paths

app = FastAPI(  title="Ryder's Checklist",
    description="Fast API Edition", # Initializes the FastAPI application
    version="3.0.0") 

# Registers routers for different features
app.include_router(admin_router, prefix="/admin", tags=["Admin"])# Adds the Admin router to the main app, prefixing all its routes with "/admin".
app.include_router(user_router, prefix="/user", tags=["User"])# Adds the User router to the main app, prefixing all its routes with "/user"


app.mount("/static", StaticFiles(directory="static"), name="static") # Mounts the 'static' Files directory making it accessible via '/static' URL 
templates = Jinja2Templates(directory=Path(__file__).parent.parent/"templates")  # Sets up Jinja2Templates for dynamic HTML rendering from templates folder
