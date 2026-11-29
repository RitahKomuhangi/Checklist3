from fastapi import FastAPI, Request # Imports FastAPI class to create the main app instance
from routes.admin_routes import router as admin_router # Imports Admin router instance from the admin_routes module and renames it as admin_router
from routes.user_routes import router as user_router # Imports User router instance from the user_routes module and renames it as user_router
from routes.vision_routes import router as vision_router # Imports Vision router instance from the vision_routes module and renames it as vision_router
from routes.activity_routes import router as activity_router # Imports Activity router instance from the activity_routes module and renames it as activity_router
from routes.ui_routes import router as ui_router # Imports UI router instance from the ui_routes module and renames it as ui_router
from routes.admin_log_routes import router as admin_log_router # Imports admin_log router instance from the admin_log_routes module and renames it as admin_log_router
from fastapi.templating import Jinja2Templates  # Imports Jinja2 template support
from fastapi.staticfiles import StaticFiles # Serves Static Files Like CSS, JS & Images
from fastapi.middleware.wsgi import WSGIMiddleware # Imports WSGI adapter to mount WSGI apps inside FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse  # For returning HTML content in the welcome route
from pathlib import Path # Provides object-oriented file system paths
from fastapi.middleware.cors import CORSMiddleware # Imports CORS to enable communication beteween frontend and backend

app = FastAPI(  title="Ryder's Checklist",
    description="Fast API Edition", # Initializes the FastAPI application
    version="3.0.0") 

# Registers routers for different features
app.include_router(admin_router, prefix="/admin", tags=["Admin"])# Adds the Admin router to the main app, prefixing all its routes with "/admin".
app.include_router(user_router, prefix="/user", tags=["User"])# Adds the User router to the main app, prefixing all its routes with "/user"
app.include_router(vision_router, prefix="/vision", tags=["Vision"]) # Adds the Vision router to the main app, prefixing all its routes with "/vision"
app.include_router(activity_router, prefix="/activity", tags=["Activity"]) # Adds the Activity router to the main app, prefixing all its routes with "/activity"
app.include_router(ui_router, prefix="/UI", tags=["UI"]) # Adds the UI router to the main app, prefixing all its routes with "/ui"
app.include_router(admin_log_router, prefix="/main", tags=["Admin_Log"]) # Adds the UI router to the main app, prefixing all its routes with "/ui"


app.mount("/static", StaticFiles(directory="static"), name="static") # Mounts the 'static' Files directory making it accessible via '/static' URL 
templates = Jinja2Templates(directory=Path(__file__).parent.parent/"templates")  # Sets up Jinja2Templates for dynamic HTML rendering from templates folder

# Redirects the root URL "/" straight to the admin login/registration page
@app.get("/", response_class=RedirectResponse) # Handles GET requests to "/"
def home():
    return RedirectResponse(url="/main/", status_code=307) # Redirects browser to "/admin"

# Domains allowed to make requests to the backend
origins = [
    "*",   # Local dev server
]

#CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      # Allows requests from these origins
    allow_credentials=True,     # Allows cookies and authentication headers
    allow_methods=["*"],        # Allows all HTTP methods 
    allow_headers=["*"],        # Allows all headers
)