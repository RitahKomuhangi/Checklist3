# Ryder's Checklist (FastAPI Edition)

This project is a build up on **Ryder's Checklist**, which was built to help Ryder Ace stay motivated and build consistent daily habits through a structured routine.

---

## About

This project has grown through three stages:
1. **Stage 1 (ICDD Course):** Started as a simple website made with pure HTML, CSS, and JavaScript.
2. **Stage 2 (Python Intermediate Course):** Added a Python backend using OOP (`Day` class), CSV files (`activities.csv`), TinyDB (`points_db.json`), and exporting data to `schedule_data.js`.
3. **Stage 3 (Current Version — FastAPI Edition):** Connected the app to a real relational database using **FastAPI**, **SQLAlchemy**, **Pydantic**, **Jinja2**, and **bcrypt**, with an **Admin-only backend** to manage routines from the browser.

---

## What It Does

**Backend (Admin & Checklist Management):**
- Organizes routines into **Seasons** / **Times of Day / Days** (Morning, Afternoon, Evening) **Activities**
- Built strictly for **Admin use** : admins can log in, register, and manage Seasons, Days, and Activities
- Provides API routes (`/activity` and `/admin`) and a web dashboard (`/UI`) to create, view, update, and delete items
- Protects admin accounts with password strength checks and `bcrypt` password hashing (`PWDHandler`)
- Feeds activities from the database to the Frontend


## Files in the Project

```text
ryders-checklist/
├── main.py                      # Main FastAPI app, static/template setup & routers
├── database/
│   └── database.py              # Database connection, SessionLocal, Base & get_db
├── models/
│   └── models.py                # Database tables (Admin, Season, Day, Activity)
├── schemas/
│   └── schemas.py               # Pydantic schemas for checking incoming/outgoing data
├── config/
│   └── pwd_handler.py           # Password strength validation & bcrypt hashing
├── crud/
│   ├── activity_operations.py   # Database functions for Seasons, Days & Activities
│   └── admin_operation.py       # Database functions for Admin users
├── routes/
│   ├── activity_routes.py       # API routes for Seasons, Days & Activities
│   ├── admin_routes.py          # API routes for Admin users
│   ├── admin_log_routes.py      # Login, register & logout routes for the Admin page
│   └── ui_routes.py             # Admin Dashboard HTML page & form routes
├── templates/
│   ├── main.html                # Admin Login & Registration page
│   ├── index.html               # Admin Dashboard page
│   └── ryder's_checklist.html   # Main checklist webpage
├── static/
│   ├── styles.css               # Admin CSS styling
│   ├── scripts.js               # Admin JavaScript
│   ├── ryder's_checklist.css    # Checklist CSS styling
│   ├── ryder's_checklist.js     # Checklist JavaScript (fetches data from backend)
│   └── imgs/                    # Icons for activities and times of day
├── tests/
│   └── test_ryders_checklist.py # Unit tests using pytest
├── .env                         # Stores DATABASE_URL secret
├── requirements.txt             # External Python libraries needed
└── README.md                    # Project guide
```

---

## How to Run

### 1. Navigate to the Project Directory
```bash
cd Checklist3
```

### 2. Create a Virtual Environment
```bash
python -m venv checklist
```

### 3. Activate the Virtual Environment
**Windows PowerShell**
```powershell
.\checklist\Scripts\Activate.ps1
```

If PowerShell blocks execution, run this command:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```
Then activate again:
```powershell
.\checklist\Scripts\Activate.ps1
```

You should see:
```text
(checklist)
```
at the start of your terminal line.

### 4. Install the Requirements
```bash
pip install -r requirements.txt
```
This installs FastAPI, SQLAlchemy, Uvicorn, bcrypt, pytest, and all other libraries used in the project.

### 5. Set Up the `.env` File
Create a `.env` file in the project folder and add your database URL

### 6. Start the FastAPI Server
```bash
uvicorn app.main:app --reload --port 5050
```

### 7. Open the App in Your Browser
- **Admin Login / Register Page:** `http://127.0.0.1:5050/main/`
- **Admin Dashboard:** `http://127.0.0.1:5050/UI/`
- **Swagger API Docs:** `http://127.0.0.1:5050/docs`
- **Checklist Website:** Open `ryder's_checklist.html` while the FastAPI server is running on port `5050`.

---

## How to Run Unit Tests

### 1. Make sure your virtual environment `(checklist)` is active and `pytest` + `httpx` are installed
```bash
pip install pytest httpx
```

### 2. Run pytest 
```bash
python -m pytest tests/unit_tests.py -v
```


---

## Python Libraries Used

| Library | What It Does |
| :--- | :--- |
| **fastapi** | Builds the web backend and REST API routes |
| **uvicorn** | Runs the FastAPI server |
| **sqlalchemy** | Connects Python classes to database tables |
| **pydantic** | Checks and validates data sent to and from the API |
| **jinja2** | Renders HTML pages with data from the backend |
| **bcrypt** | Hashes passwords so they are stored safely |
| **python-dotenv** | Loads `DATABASE_URL` from the `.env` file |
| **pytest** | Runs unit tests to check that routes and CRUD functions work |

---

## Author
**Ritah Komuhangi**  
*ReDI School of Digital Integration — 2026*