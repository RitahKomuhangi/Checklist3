from fastapi import APIRouter, HTTPException, Depends # Imports APIRouter for modular routes, HTTPException for HTTP errors, and Depends for DI
from sqlalchemy.orm import Session # Imports SQLAlchemy ORM Session class for database queries
from database.database import get_db, engine, Base # Imports database session dependency, engine, and declarative Base
from crud.activity_operations import SeasonCRUD, DayCRUD, ActivityCRUD # Imports CRUD classes for database operations
from schemas.schemas import CreateSeason, ReadSeason, CreateDay, ReadDay, CreateActivity, ReadActivity # Imports Pydantic request and response schemas
from typing import List # Imports List for type hinting

# Initializes database tables and router
Base.metadata.create_all(bind=engine) # Creates database tables based on models if not yet present
router = APIRouter() # Router configuration for hierarchy endpoints

secrud = SeasonCRUD() # Initializes SeasonCRUD class instance to perform Season DB operations
dacrud = DayCRUD() # Initializes DayCRUD class instance to perform Day DB operations
accrud = ActivityCRUD() # Initializes ActivityCRUD class instance to perform Activity DB operations

# SEASON ROUTES
# Route to get all seasons from the database
@router.get("/seasons", response_model=List[ReadSeason], response_model_exclude_none=True) # GET /activity/seasons returns a list of seasons
def get_seasons(db: Session = Depends(get_db)): # Injects DB session dependency
    try:
        return secrud.get_all_seasons(db) # Calls CRUD function to retrieve all seasons
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# Route to get a single season by name
@router.get("/seasons/{name}", response_model=ReadSeason, response_model_exclude_none=True) # GET /activity/seasons/{name} fetches one season
def get_season(name: str, db: Session = Depends(get_db)): # Accepts name path and injects DB session
    season = secrud.get_season_by_name(db, name) # Calls CRUD function to get season by name
    if not season:
        raise HTTPException(status_code=404, detail="Season not found") # Returns 404 if season doesn't exist
    return season # Returns the found season

# Route to create a season in the database
@router.post("/season", response_model=ReadSeason, response_model_exclude_none=True) # POST /activity/season creates a season
def create_season(season: CreateSeason, db: Session = Depends(get_db)): # Accepts season payload and injects DB session
    existing = secrud.get_season_by_name(db, season.name) # Checks if season already exists
    if existing:
        raise HTTPException(status_code=400, detail="Season already exists") # Prevents duplicate season names
    try:
        new_season = secrud.create_season(db, season) # Calls CRUD function to create a new season
        return new_season # Returns the newly created season
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected database or logic errors

# Route to update a season using its name
@router.put("/update-season/{name}", response_model=ReadSeason) # PUT /activity/update-season/{name} updates a season
def update_season(name: str, season: CreateSeason, db: Session = Depends(get_db)): # Accepts name, updated data, and injects DB session
    updated = secrud.update_season(db, name, season) # Passes season payload to CRUD update method
    if not updated:
        raise HTTPException(status_code=404, detail="Season not found") # Raises 404 if season isn't found
    return updated # Returns the updated season

# Route to delete a season using its name
@router.delete("/delete-season/{name}", response_model=ReadSeason) # DELETE /activity/delete-season/{name} removes a season
def delete_season(name: str, db: Session = Depends(get_db)): # Accepts name path and injects DB session
    se = secrud.delete_season(db, name) # Calls CRUD delete function by name
    if not se:
        raise HTTPException(status_code=404, detail="Season not found") # Raises 404 if season isn't found
    return se # Returns the deleted season

# Route to delete all seasons
@router.delete("/seasons", response_model=List[ReadSeason]) # DELETE /activity/seasons removes all seasons
def delete_all_seasons(db: Session = Depends(get_db)): # Injects DB session dependency
    try:
        se = secrud.get_all_seasons(db) # Retrieves all seasons to check if any exist
        if not se:
            raise HTTPException(status_code=404, detail="No Seasons found") # Raises 404 if no seasons exist
        deleted = secrud.delete_all_seasons(db) # Calls CRUD function to delete all seasons
        return deleted # Returns list of deleted seasons
    except HTTPException:
        raise # Preserves HTTPException status codes like 404
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# DAY ROUTES
# Route to get all days from the database
@router.get("/days", response_model=List[ReadDay], response_model_exclude_none=True) # GET /activity/days returns a list of days
def get_days(db: Session = Depends(get_db)): # Injects DB session dependency
    try:
        return dacrud.get_all_days(db) # Calls CRUD function to retrieve all days
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# Route to get a single day by name
@router.get("/days/{name}", response_model=ReadDay, response_model_exclude_none=True) # GET /activity/days/{name} fetches one day
def get_day(name: str, db: Session = Depends(get_db)): # Accepts name path and injects DB session
    day = dacrud.get_day_by_name(db, name) # Calls CRUD function to get day by name
    if not day:
        raise HTTPException(status_code=404, detail="Day not found") # Returns 404 if day doesn't exist
    return day # Returns the found day

# Route to create a day under a season in the database
@router.post("/day", response_model=ReadDay, response_model_exclude_none=True) # POST /activity/day creates a day
def create_day(day: CreateDay, db: Session = Depends(get_db)): # Accepts day payload and injects DB session
    try:
        return dacrud.create_day(db, day) # Calls CRUD function to create a new day
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) # Returns 400 for duplicate or invalid season errors
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected database or logic errors

# Route to update a day using its name
@router.put("/update-day/{name}", response_model=ReadDay) # PUT /activity/update-day/{name} updates a day
def update_day(name: str, day: CreateDay, db: Session = Depends(get_db)): # Accepts name, updated data, and injects DB session
    try:
        updated = dacrud.update_day(db, name, day) # Calls CRUD function to update day and parent season
        if not updated:
            raise HTTPException(status_code=404, detail="Day not found") # Raises 404 if day isn't found
        return updated # Returns the updated day
    except HTTPException:
        raise # Preserves HTTPException status codes like 404
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# Route to delete a day using its name
@router.delete("/delete-day/{name}", response_model=ReadDay) # DELETE /activity/delete-day/{name} removes a day
def delete_day(name: str, db: Session = Depends(get_db)): # Accepts name path and injects DB session
    deleted = dacrud.delete_day(db, name) # Calls CRUD delete function by name
    if not deleted:
        raise HTTPException(status_code=404, detail="Day not found") # Raises 404 if day isn't found
    return deleted # Returns the deleted day

# ACTIVITY ROUTES
# Route to get all activities from the database
@router.get("/activities", response_model=List[ReadActivity], response_model_exclude_none=True) # GET /activity/activities returns a list of activities
def get_activities(db: Session = Depends(get_db)): # Injects DB session dependency
    try:
        return accrud.get_all_activities(db) # Calls CRUD function to retrieve all activities
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# Route to get a single activity by name
@router.get("/activities/{name}", response_model=ReadActivity, response_model_exclude_none=True) # GET /activity/activities/{name} fetches one activity
def get_activity(name: str, db: Session = Depends(get_db)): # Accepts name path and injects DB session
    activity = accrud.get_activity_by_name(db, name) # Calls CRUD function to get activity by name
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found") # Returns 404 if activity doesn't exist
    return activity # Returns the found activity

# Route to create an activity under a day and season in the database
@router.post("/activity", response_model=ReadActivity, response_model_exclude_none=True) # POST /activity/activity creates an activity
def create_activity(activity: CreateActivity, db: Session = Depends(get_db)): # Accepts activity payload and injects DB session
    try:
        return accrud.create_activity(db, activity) # Calls CRUD function to create a new activity
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) # Returns 400 for missing parent references
    except HTTPException:
        raise # Preserves 400, 404, and 409 HTTP exceptions from CRUD
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected database or logic errors

# Route to update an activity using its name
@router.put("/update-activity/{name}", response_model=ReadActivity) # PUT /activity/update-activity/{name} updates an activity
def update_activity(name: str, activity: CreateActivity, db: Session = Depends(get_db)): # Accepts name, updated data, and injects DB session
    try:
        updated = accrud.update_activity(db, name, activity) # Calls CRUD function to update activity, day, and season
        if not updated:
            raise HTTPException(status_code=404, detail="Activity not found") # Raises 404 if activity isn't found
        return updated # Returns the updated activity
    except HTTPException:
        raise # Preserves 400 and 404 HTTP exceptions from CRUD
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# Route to delete an activity using its name
@router.delete("/delete-activity/{name}", response_model=ReadActivity) # DELETE /activity/delete-activity/{name} removes an activity
def delete_activity(name: str, db: Session = Depends(get_db)): # Accepts name path and injects DB session
    try:
        return accrud.delete_activity(db, name) # Calls CRUD delete function by name
    except HTTPException:
        raise # Preserves 404 if activity isn't found
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected errors and returns HTTP 500

# # BULK ACTIVITIES ROUTES
# # Route to create bulk activities in the database
# @router.post("/activities/bulk", response_model=List[ReadActivity], response_model_exclude_none=True) # POST /activities/bulk creates multiple activities at once 
# def create_bulk_activities(activities: CreateBulkActivities, db: Session = Depends(get_db)): # Accepts bulk activities data and injects DB session dependency
#     try:
#         return accrud.create_bulk_activities(db, activities) # Calls CRUD function to create all activities together
#     except ValueError as ve:
#         db.rollback() # Rolls back changes on invalid input
#         raise HTTPException(status_code=400, detail=str(ve)) # Handles bad input
#     except HTTPException:
#         db.rollback() # Rolls back changes on HTTP exceptions from CRUD
#         raise # Preserves 400, 404, and 409 HTTP exceptions from CRUD
#     except Exception as e:
#         db.rollback() # Rolls back changes on unexpected errors
#         raise HTTPException(status_code=500, detail=str(e)) # Handles unexpected DB or logic errors