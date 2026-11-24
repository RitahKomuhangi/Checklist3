from fastapi import FastAPI # Imports FastAPI class to create the main app instance
from routes.admin_routes import router as admin_router # Imports Admin router instance from the admin_routes module and renames it as admin_router
from routes.user_routes import router as user_router # Imports User router instance from the user_routes module and renames it as user_router

app = FastAPI(  title="Ryder's Checklist",
    description="Fast API Edition", # Initializes the FastAPI application
    version="3.0.0") 


# Registers routers for different features
app.include_router(admin_router, prefix="/admin", tags=["Admin"])# Adds the Admin router to the main app, prefixing all its routes with "/admin".
app.include_router(user_router, prefix="/user", tags=["User"])# Adds the User router to the main app, prefixing all its routes with "/user"