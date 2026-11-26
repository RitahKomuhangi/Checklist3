from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends # Imports FastAPI routing, file/form handling, errors, and dependencies
from sqlalchemy.orm import Session # Imports SQLAlchemy Session class for database queries
import cv2 # Imports OpenCV library for image processing
import numpy as np # Imports NumPy for array handling
from database.database import get_db # Imports database session dependency
from crud.user_operations import UserCRUD # Imports UserCRUD for database operations
from schemas.schemas import ReadUser # Imports ReadUser schema for response serialization

router = APIRouter() # Creates router for face endpoints
ucrud = UserCRUD() # Initializes UserCRUD instance
# face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml") # Loads basic OpenCV face detector

# # Route to save a user's face image to the database
# @router.post("/save-face", response_model=ReadUser) # POST /save-face saves face image for a user
# def save_face(last_name: str = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db)):
#     img_bytes = file.file.read() # Reads uploaded file bytes
#     img = cv2.imdecode(np.asarray(bytearray(img_bytes), dtype=np.uint8), cv2.IMREAD_GRAYSCALE) # Converts uploaded bytes into a grayscale OpenCV image
#     faces = face_detector.detectMultiScale(img, 1.1, 5) # Detects faces in the image
#     if len(faces) == 0:
#         raise HTTPException(status_code=400, detail="No face found") # Raises error if no face is detected

#     x, y, w, h = faces[0] # Gets first detected face box
#     face = cv2.resize(img[y:y+h, x:x+w], (100, 100)) # Crops and resizes face to 100x100
#     _, face_jpg = cv2.imencode(".jpg", face) # Encodes face as JPEG

#     user = ucrud.save_face(db, last_name, face_jpg.tobytes()) # Saves face bytes to the user in DB
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found") # Raises error if user does not exist
#     return user # Returns user

# # Route to log in using a face image
# @router.post("/login", response_model=ReadUser) # POST /login compares face against saved users
# def face_login(file: UploadFile = File(...), db: Session = Depends(get_db)):
#     img_bytes = file.file.read() # Reads uploaded file bytes
#     img = cv2.imdecode(np.asarray(bytearray(img_bytes), dtype=np.uint8), cv2.IMREAD_GRAYSCALE) # Converts uploaded bytes into a grayscale OpenCV image
#     faces = face_detector.detectMultiScale(img, 1.1, 5) # Detects faces in the image
#     if len(faces) == 0:
#         raise HTTPException(status_code=400, detail="No face found") # Raises error if no face is detected

#     x, y, w, h = faces[0] # Gets first detected face box
#     login_face = cv2.resize(img[y:y+h, x:x+w], (100, 100)) # Crops and resizes face to 100x100

#     for user in ucrud.get_users_with_face(db): # Loops through users who have a saved face
#         saved_face = cv2.imdecode(np.asarray(bytearray(user.face_image), dtype=np.uint8), cv2.IMREAD_GRAYSCALE) # Loads saved face image from DB
#         if np.mean(np.abs(login_face - saved_face)) < 35: # Checks basic pixel difference
#             return user # Logs in and returns matching user

#     raise HTTPException(status_code=401, detail="Face not recognized") # Raises error if no face matches