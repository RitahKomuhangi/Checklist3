from fastapi import APIRouter, Request, Form, Depends, HTTPException # Imports APIRouter to create a modular group of API Routes
from fastapi.responses import HTMLResponse, RedirectResponse # Imports response classes to return rendered HTML pages & to redirect client to another URL after a POST
from fastapi.templating import Jinja2Templates # Imports Jinja2Templates to enable server-side rendering of HTML templates with variables.
from crud.activity_operations import SeasonCRUD, DayCRUD, ActivityCRUD # Imports CRUD operations for database interaction
from schemas.schemas import CreateSeason, CreateDay, CreateActivity # Imports request and response schemas respectively
from sqlalchemy.orm import Session # Imports SQLAlchemy ORM database Session class for querying data
from database.database import get_db, engine, Base # Imports SQLAlchemy engine connected to the database, dependency function to provide DB Session and declarative Base for models to create tables
from typing import List, Optional # Imports typing support

Base.metadata.create_all(bind=engine) # Creates all database tables based on the models if not yet existent
router = APIRouter() # Creates a router instance to group related routes
templates = Jinja2Templates(directory="templates") # Initializes templates
secrud = SeasonCRUD() # Initializes Season CRUD class instance to perform DB Operations
dacrud = DayCRUD() # Initializes Day CRUD class instance to perform DB Operations
accrud = ActivityCRUD() # Initializes Activity CRUD class instance to perform DB Operations

# MAIN ROUTE
@router.get("/", response_class=HTMLResponse) # GET / renders the main UI page
def root_page(request: Request, db: Session = Depends(get_db), msg: str = ""): # Injects DB Session dependency plus message to display back to user as a string

   seasons = secrud.get_all_seasons(db) # Fetches all seasons from the database using the CRUD class
   days = dacrud.get_all_days(db) # Fetches all days (time of day) from the database using the CRUD class
   activities = accrud.get_all_activities(db) # Fetches all activities from the database using the CRUD class

   grouped = {} # Initializes grouped dictionary for Season -> Day -> Activities
   for season in seasons:
      grouped[str(season.name)] = {} # Ensures season key is a hashable string
   for day in days:
      s_name = day.season_name or (day.season.name if day.season else None) # Gets parent season name
      if s_name:
         s_key = str(s_name) # Ensures season key is a hashable string
         d_key = str(day.name) # Ensures day key is a hashable string
         grouped.setdefault(s_key, {}) # Ensures season key exists
         grouped[s_key][d_key] = {"description": day.description or "", "activities": []} # Adds day bucket under season
   for activity in activities:
      s_name = activity.season_name or (activity.season.name if activity.season else None) # Gets grandparent season name
      d_name = activity.day_name or (activity.day.name if activity.day else None) # Gets parent day name
      if s_name and d_name:
         s_key = str(s_name) # Ensures season key is a hashable string
         d_key = str(d_name) # Ensures day key is a hashable string
         grouped.setdefault(s_key, {}) # Ensures season key exists
         grouped[s_key].setdefault(d_key, {"description": "", "activities": []}) # Ensures day key exists
         grouped[s_key][d_key]["activities"].append(activity) # Appends activity under season and day

   return templates.TemplateResponse(
       request=request,
       name="index.html",
       context={
           "request": request,
           "grouped": grouped,
           "seasons": seasons,
           "days": days,
           "activities": activities,
           "msg": msg,
       },
   ) # Renders index.html cleanly with Starlette TemplateResponse

# SEASON ROUTES (Grandparent)
# POST route at "/season" to handle form submissions to form new seasons.
@router.post("/season")
def create_season(
    name: str = Form(...), # Accepts season name from form data
    db: Session = Depends(get_db), # Injects DB Session dependency
    ):

    # Checks if a season already exists in the database.
    existing = secrud.get_season_by_name(db, name) # Queries database for existing season with same name
    if existing:
        return RedirectResponse("/UI?msg=season_exists", status_code=303) # Redirects back to home page without creating duplicate, if it exists

    # Or Else creates the new season by wrapping the data in the Pydantic schema.
    season = CreateSeason(name=name) # Wraps form data in Pydantic schema for validation
    secrud.create_season(db, season) # Calls CRUD function to create new season in database

    return RedirectResponse("/UI?msg=season_created", status_code=303) # Redirects back to home page after successful creation

# POST route at "/update-season" to make changes to the season.
@router.post("/update-season")
def update_season(
    original_name: str = Form(...), # Accepts original season name to identify which record to update
    name: str = Form(...), # Accepts new season name from form data
    db: Session = Depends(get_db), # Injects DB Session dependency
    ):

    season_data = CreateSeason(name=name) # Wraps updated data in Pydantic schema for validation
    updateddata = secrud.update_season(db, original_name, season_data) # Calls CRUD function to update season in database

    if not updateddata: # Checks if update was successful
        return RedirectResponse("/UI?msg=season_notfound", status_code=303) # Redirects with error message if season not found

    return RedirectResponse("/UI?msg=season_updated", status_code=303) # Redirects back to home page after successful update

# POST route at "/delete-season" for deleting a season
@router.post("/delete-season")
def delete_season(name: str = Form(...), db: Session = Depends(get_db)): # Accepts the season name to delete and DB session.
    # Checks if the season to delete exists
    if not secrud.get_season_by_name(db, name): # Queries database to verify season exists before deletion
        return RedirectResponse("/UI?msg=season_notfound", status_code=303) # Redirects with error message if season not found

    secrud.delete_season(db, name) # Performs the deletion from the database.
    return RedirectResponse("/UI?msg=season_deleted", status_code=303) # Redirects back to home page after deletion.

# DAY / TIME OF DAY ROUTES 
# POST route at "/day" to handle form submissions to form a new day.
@router.post("/day")
def create_day(
    name: str = Form(...), # Accepts day / time of day name from form data
    season_name: str = Form(...), # Accepts parent season name from form data
    description: str | None = Form(None), # Accepts optional description from form data
    db: Session = Depends(get_db), # Injects DB Session dependency
    ):

    # Checks if a day already exists in the database.
    existing = dacrud.get_day_by_name(db, name) # Queries database for existing day with same name
    if existing:
        return RedirectResponse("/UI?msg=day_exists", status_code=303) # Redirects back to home page without creating duplicate, if it exists

    # Or Else creates the new day by wrapping the data in the Pydantic schema.
    day = CreateDay(name=name, season_name=season_name, description=description) # Wraps form data in Pydantic schema for validation
    dacrud.create_day(db, day) # Calls CRUD function to create new day in database

    return RedirectResponse("/UI?msg=day_created", status_code=303) # Redirects back to home page after successful creation

# POST route at "/update-day" to make changes to the day.
@router.post("/update-day")
def update_day(
    original_name: str = Form(...), # Accepts original day name to identify which record to update
    name: str = Form(...), # Accepts new day name from form data
    season_name: str = Form(...), # Accepts parent season name from form data
    description: str | None = Form(None), # Accepts optional new description from form data
    db: Session = Depends(get_db), # Injects DB Session dependency
    ):

    day_data = CreateDay(name=name, season_name=season_name, description=description) # Wraps updated data in Pydantic schema for validation
    updateddata = dacrud.update_day(db, original_name, day_data) # Calls CRUD function to update day in database

    if not updateddata: # Checks if update was successful
        return RedirectResponse("/UI?msg=day_notfound", status_code=303) # Redirects with error message if day not found

    return RedirectResponse("/UI?msg=day_updated", status_code=303) # Redirects back to home page after successful update

# POST route at "/delete-day" for deleting a day
@router.post("/delete-day")
def delete_day(name: str = Form(...), db: Session = Depends(get_db)): # Accepts the day name to delete and DB session.
    # Checks if the day to delete exists
    if not dacrud.get_day_by_name(db, name): # Queries database to verify day exists before deletion
        return RedirectResponse("/UI?msg=day_notfound", status_code=303) # Redirects with error message if day not found

    dacrud.delete_day(db, name) # Performs the deletion from the database.
    return RedirectResponse("/UI?msg=day_deleted", status_code=303) # Redirects back to home page after deletion.

# ACTIVITY ROUTES
# POST route at "/activity" to handle form submissions to form a new activity.
@router.post("/activity") # POST /UI/activity handles new activity form submission
def create_activity(
    name: str = Form(...), # Accepts activity name from form data
    season_name: str = Form(...), # Accepts grandparent season name from form data
    day_name: str = Form(...), # Accepts parent day name from form data
    db: Session = Depends(get_db), # Injects DB Session dependency
    ):

    # Checks if an activity already exists in the database.
    existing = accrud.get_activity_by_name(db, name) # Queries database for existing activity with same name
    if existing:
        return RedirectResponse("/UI/?msg=activity_exists", status_code=303) # Redirects back to home page without creating duplicate, if it exists

    # Or Else creates the new activity by wrapping the data in the Pydantic schema.
    activity = CreateActivity(name=name, season_name=season_name, day_name=day_name) # Wraps form data in Pydantic schema for validation
    accrud.create_activity(db, activity) # Calls CRUD function to create new activity in database

    return RedirectResponse("/UI/?msg=activity_created", status_code=303) # Redirects back to home page after successful creation
    
# POST route at "/update-activity" to make changes to the activity.
@router.post("/update-activity")
def update_activity(
    original_name: str = Form(...), # Accepts original activity name to identify which record to update
    name: str = Form(...), # Accepts new activity name from form data
    season_name: str = Form(...), # Accepts grandparent season name from form data
    day_name: str = Form(...), # Accepts parent day name from form data
    db: Session = Depends(get_db), # Injects DB Session dependency
    ):

    activity_data = CreateActivity(name=name, season_name=season_name, day_name=day_name) # Wraps updated data in Pydantic schema for validation
    updateddata = accrud.update_activity(db, original_name, activity_data) # Calls CRUD function to update activity in database

    if not updateddata: # Checks if update was successful
        return RedirectResponse("/UI?msg=activity_notfound", status_code=303) # Redirects with error message if activity not found

    return RedirectResponse("/UI?msg=activity_updated", status_code=303) # Redirects back to home page after successful update

# POST route at "/delete-activity" for deleting an activity
@router.post("/delete-activity")
def delete_activity(name: str = Form(...), db: Session = Depends(get_db)): # Accepts the activity name to delete and DB session.
    # Checks if the activity to delete exists
    if not accrud.get_activity_by_name(db, name): # Queries database to verify activity exists before deletion
        return RedirectResponse("/UI?msg=activity_notfound", status_code=303) # Redirects with error message if activity not found

    accrud.delete_activity(db, name) # Performs the deletion from the database.
    return RedirectResponse("/UI?msg=activity_deleted", status_code=303) # Redirects back to home page after deletion.

