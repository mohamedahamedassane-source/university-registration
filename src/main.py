
from fastapi import FastAPI

from router import (
    program,
    auth,
    profile,
    application_history,
    application_submission,
    document
)

from db.database import test_database_connection


app = FastAPI(
    title="University Registration API",
    description=(
        "Online University Admission and Registration System"
    ),
    version="1.0.0"
)


# ==========================================
# REGISTER API ROUTERS
# ==========================================

app.include_router(program.router)
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(application_history.router)
app.include_router(application_submission.router)
app.include_router(document.router)
app.include_router(document.admin_router)

# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to University Registration API",
        "status": "running"
    }


# ==========================================
# APPLICATION HEALTH
# ==========================================

@app.get("/Registration")
def health():

    return {
        "status": "healthy",
        "application": "University Registration API"
    }


# ==========================================
# DATABASE HEALTH
# ==========================================

@app.get("/database")
def database_health():

    return test_database_connection()
