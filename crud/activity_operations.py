
from fastapi import HTTPException # Imports HTTPException to raise HTTP status errors in CRUD checks
from sqlalchemy.orm import Session # Imports SQLAlchemy Session for DB operations
from models.models import Season, Day, Activity # Imports all SQLAlchemy ORM models
from schemas.schemas import CreateSeason, CreateDay, CreateActivity # Imports Pydantic schemas for request validation and response formatting

# SEASON OPERATIONS
class SeasonCRUD:
    def create_season(self, db: Session, season: CreateSeason):
        new_season = Season(**season.model_dump()) # Creates new instance of Season ORM Model
        db.add(new_season) # Adds new season object to the current database session
        db.commit() # Commits the session to save the new season permanently to the database
        db.refresh(new_season) # Refreshes the new_season object to get auto-generated fields like id
        return new_season # Returns newly created season instance with id

    # Function to get all seasons from the database with active database session as parameter
    def get_all_seasons(self, db: Session):
        return db.query(Season).all() # Queries the Seasons table, retrieves all rows, and returns them as a list

    # Function to return a single season by name with active database session as parameter
    def get_season_by_name(self, db: Session, name: str):
        return db.query(Season).filter(Season.name == name).first() # Filters Seasons by name and returns the first match or None

    # Function to update a Season from the database identified by name
    def update_season(self, db: Session, name: str, season_data: CreateSeason):
        S = self.get_season_by_name(db, name) # Retrieves the season by name
        if not S:
            return None # Returns None if season isn't found

        # Proceeds with updating if the season exists in the database
        S.name = season_data.name # Updates season name with new data
        db.commit() # Commits the transaction to save updated season data
        db.refresh(S) # Refreshes the instance to retrieve updated data
        return S # Returns the updated season instance

    # Function to delete a Season from the database identified by name
    def delete_season(self, db: Session, name: str):
        S = self.get_season_by_name(db, name) # Retrieves the season by name before deleting
        if S:
            db.delete(S) # Marks the season for deletion in the current session
            db.commit() # Commits the transaction to remove the season permanently
        return S # Returns deleted season instance or None if not found

    # Function to delete all Seasons
    def delete_all_seasons(self, db: Session):
        SS = self.get_all_seasons(db) # Retrieves all seasons before deleting
        for season in SS:
            db.delete(season) # Marks each season for deletion
        db.commit() # Commits the transaction to remove all seasons permanently
        return SS # Returns list of deleted seasons

# DAY OPERATIONS
class DayCRUD:
    def create_day(self, db: Session, day: CreateDay):
        # Checks if a day with the same name already exists to prevent duplicates
        existing_day = db.query(Day).filter(Day.name == day.name).first()
        if existing_day:
            raise ValueError("Day with this name already exists.")

        # Initializes season_id to None
        season_id = None

        # Checks if the Season with the given name exists
        if day.season_name:
            season = db.query(Season).filter(Season.name == day.season_name).first()
            if not season:
                raise ValueError("Season not found")
            season_id = season.id

        # Raises ValueError if no valid Season was resolved
        if not season_id:
            raise ValueError("A Day must belong to a Season.")

        new_day = Day(name=day.name, description=day.description, season_id=season_id) # Creates new Day ORM instance linked to Season
        db.add(new_day) # Adds new day object to the current database session
        db.commit() # Commits the session to save the new day permanently
        db.refresh(new_day) # Refreshes the new_day object to get auto-generated fields like id
        return new_day # Returns newly created day instance with id

    # Function to get all days from the database with active database session as parameter
    def get_all_days(self, db: Session):
        return db.query(Day).all() # Queries the Days table and returns all rows

    # Function to return a single day by name with active database session as parameter
    def get_day_by_name(self, db: Session, name: str):
        return db.query(Day).filter(Day.name == name).first() # Filters Days by name and returns first match or None

    # Function to update a Day in the database using its name
    def update_day(self, db: Session, name: str, day_data: CreateDay):
        D = self.get_day_by_name(db, name) # Retrieves the day by name
        if not D:
            return None # Returns None if day isn't found

        # Fetches the Season associated with the provided season name
        season = db.query(Season).filter(Season.name == day_data.season_name).first()
        if not season:
            raise HTTPException(status_code=404, detail=f"Season '{day_data.season_name}' not found")

        # Proceeds with updating if the day and season exist
        D.name = day_data.name # Updates day name
        D.description = day_data.description # Updates day description
        D.season_id = season.id # Updates Season foreign key
        db.commit() # Commits the transaction to update the day data
        db.refresh(D) # Refreshes the instance to retrieve updated day data
        return D # Returns the updated day instance

    # Function to delete a Day from the database identified by name
    def delete_day(self, db: Session, name: str):
        D = self.get_day_by_name(db, name) # Retrieves the day by name before deleting
        if D:
            db.delete(D) # Marks the day for deletion
            db.commit() # Commits the transaction to remove the day permanently
            return D # Returns deleted day instance
        return None # Returns None if day isn't found

# ACTIVITY OPERATIONS
class ActivityCRUD:
    def create_activity(self, db: Session, activity: CreateActivity):
        season_id = None # Initializes season_id to None
        day_id = None # Initializes day_id to None

        # Checks if the Season with the given name exists
        if activity.season_name:
            season = db.query(Season).filter(Season.name == activity.season_name).first() # Queries Season by name
            if not season:
                raise HTTPException(status_code=404, detail="Season not found") # Raises 404 if Season does not exist
            season_id = season.id # Stores resolved Season primary key

        # Checks if the Day with the given name exists (scoped to season_id if provided)
        if activity.day_name:
            day_query = db.query(Day).filter(Day.name == activity.day_name) # Starts Day query by name
            if season_id is not None:
                day_query = day_query.filter(Day.season_id == season_id) # Narrows Day lookup to the matching Season
            day = day_query.first() # Retrieves the matching Day or None
            if not day:
                raise HTTPException(status_code=404, detail="Day not found") # Raises 404 if Day does not exist
            day_id = day.id # Stores resolved Day primary key

        # Raises ValueError if no valid Day was resolved
        if not day_id:
            raise ValueError("An Activity must belong to a Day.") # Ensures an Activity always has a Day

        # Validates that the Day belongs to the specified Season
        if season_id and day.season_id != season_id:
            raise HTTPException(
                status_code=400,
                detail=f"Day '{activity.day_name}' does not belong to Season '{activity.season_name}'"
            ) # Rejects mismatched Season and Day

        # Checks if an activity with the same name already exists under the same Season and Day
        existing_activity = db.query(Activity).filter(
            Activity.name == activity.name,
            Activity.season_id == day.season_id,
            Activity.day_id == day.id,
        ).first() # Checks for duplicate activity within the same Season and Day
        if existing_activity:
            raise HTTPException(status_code=409, detail="Activity already exists under the same Season and Day.") # Raises 409 conflict on duplicate

        # Creates new Activity ORM instance linked to Season and Day
        new_activity = Activity(name=activity.name, day_id=day.id, season_id=day.season_id) # Instantiates Activity ORM model
        db.add(new_activity) # Adds new activity object to the current database session
        db.commit() # Commits the session to save the new activity permanently
        db.refresh(new_activity) # Refreshes the new_activity object to get auto-generated fields like id
        return new_activity # Returns newly created activity instance with id

    # # Function to create multiple activities at once under a Season and Day
    # def create_bulk_activities(self, db: Session, bulk_data):
    #     season_id = None # Initializes season_id to None

    #     # Checks if the Season with the given name exists
    #     if bulk_data.season_name:
    #         season = db.query(Season).filter(Season.name == bulk_data.season_name).first() # Queries Season by name
    #         if not season:
    #             raise HTTPException(status_code=404, detail="Season not found") # Raises 404 if Season does not exist
    #         season_id = season.id # Stores resolved Season primary key

    #     # Checks if the Day with the given name exists (scoped to season_id if provided)
    #     day_query = db.query(Day).filter(Day.name == bulk_data.day_name) # Starts Day query by name
    #     if season_id is not None:
    #         day_query = day_query.filter(Day.season_id == season_id) # Narrows Day lookup to the matching Season
    #     day = day_query.first() # Retrieves the matching Day or None
    #     if not day:
    #         raise HTTPException(status_code=404, detail="Day not found") # Raises 404 if Day does not exist

    #     # Validates that the Day belongs to the specified Season
    #     if season_id and day.season_id != season_id:
    #         raise HTTPException(
    #             status_code=400,
    #             detail=f"Day '{bulk_data.day_name}' does not belong to Season '{bulk_data.season_name}'"
    #         ) # Rejects mismatched Season and Day

    #     requested_names = [item.name for item in bulk_data.activities] # Collects all requested activity names

    #     # Checks for duplicate names within the bulk payload itself
    #     if len(requested_names) != len(set(requested_names)):
    #         raise HTTPException(status_code=400, detail="Duplicate activity names in bulk request.") # Rejects duplicate names in the same request

    #     # Checks if any requested activity already exists under the same Season and Day
    #     existing_activities = db.query(Activity).filter(
    #         Activity.name.in_(requested_names),
    #         Activity.season_id == day.season_id,
    #         Activity.day_id == day.id,
    #     ).all() # Queries existing matching activities in one query
    #     if existing_activities:
    #         raise HTTPException(status_code=409, detail="One or more activities already exist under the same Season and Day.") # Raises 409 conflict if any already exist

    #     new_activities = [] # List to collect newly created Activity ORM instances

    #     # Creates Activity ORM instances for every item in the bulk request
    #     for item in bulk_data.activities:
    #         new_activity = Activity(name=item.name, day_id=day.id, season_id=day.season_id) # Instantiates Activity ORM model
    #         db.add(new_activity) # Adds new activity object to the current database session
    #         new_activities.append(new_activity) # Appends instance to list

    #     db.commit() # Commits all new activities in a single transaction

    #     # Refreshes each created activity to populate auto-generated fields like id
    #     for act in new_activities:
    #         db.refresh(act) # Refreshes activity instance from DB

    #     return new_activities # Returns list of all newly created activities

    # Function to get all activities from the database with active database session as parameter
    def get_all_activities(self, db: Session):
        return db.query(Activity).all() # Queries the Activities table and returns all rows

    # Function to return a single activity by name with active database session as parameter
    def get_activity_by_name(self, db: Session, name: str):
        return db.query(Activity).filter(Activity.name == name).first() # Filters Activities by name and returns first match or None

    # Function to update an Activity in the database using its name
    def update_activity(self, db: Session, name: str, activity_data: CreateActivity):
        A = self.get_activity_by_name(db, name) # Retrieves the activity by name
        if not A:
            return None # Returns None if activity isn't found

        # Fetches the Season associated with the provided season name
        season = db.query(Season).filter(Season.name == activity_data.season_name).first()
        if not season:
            raise HTTPException(status_code=404, detail=f"Season '{activity_data.season_name}' not found")

        # Fetches the Day associated with the provided day name
        day = db.query(Day).filter(Day.name == activity_data.day_name).first()
        if not day:
            raise HTTPException(status_code=404, detail=f"Day '{activity_data.day_name}' not found")

        # Validates that the Day belongs to the grandparent Season
        if day.season_id != season.id:
            raise HTTPException(
                status_code=400,
                detail=f"Day '{activity_data.day_name}' does not belong to Season '{activity_data.season_name}'"
            )

        # Proceeds with updating if activity, day, and season are valid
        A.name = activity_data.name # Updates activity name
        A.season_id = season.id # Updates Season foreign key
        A.day_id = day.id # Updates Day foreign key
        db.commit() # Commits the transaction to update the activity data
        db.refresh(A) # Refreshes the instance to retrieve updated activity data
        return A # Returns the updated activity instance

    # Function to delete an Activity from the database identified by name
    def delete_activity(self, db: Session, name: str):
        A = self.get_activity_by_name(db, name) # Retrieves the activity by name before deleting
        if not A:
            raise HTTPException(status_code=404, detail="Activity not found") # Raises 404 if activity isn't found

        db.delete(A) # Marks the activity for deletion
        db.commit() # Commits the transaction to remove the activity permanently
        return A # Returns the deleted activity instance 