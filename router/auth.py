
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.database import get_db
from schemas.auth import (
    RegisterRequest,
    LoginRequest,
    AuthResponse
)
from services.auth_service import (
    register_student,
    authenticate_student,
    authenticate_staff
)
from src.security import create_access_token
from src.dependencies import get_current_user

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


# ==========================================
# STUDENT REGISTRATION
# ==========================================

@router.post("/register", response_model=AuthResponse, status_code=201)
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):

    student_data = data.model_dump()

    student = register_student(db, student_data)

    token = create_access_token(
        applicant_id=student["id"],
        role="student"
    )

    return {
        "message": "Student account created successfully.",
        "user": student,
        "access_token": token,
        "token_type": "bearer"
    }


# ==========================================
# STUDENT LOGIN
# ==========================================

@router.post("/login", response_model=AuthResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    student = authenticate_student(
        db,
        data.email,
        data.password
    )

    token = create_access_token(
        applicant_id=student["id"],
        role="student"
    )

    return {
        "message": "Login successful.",
        "user": student,
        "access_token": token,
        "token_type": "bearer"
    }


# ==========================================
# STAFF LOGIN
# ==========================================

@router.post("/staff/login", response_model=AuthResponse)
def staff_login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    staff = authenticate_staff(
        db,
        data.email,
        data.password
    )

    if staff["role"] not in ("admin", "staff"):
        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail="This staff role is not configured for API access."
        )

    token = create_access_token(
        applicant_id=staff["id"],
        role=staff["role"]
    )

    return {
        "message": "Staff login successful.",
        "user": staff,
        "access_token": token,
        "token_type": "bearer"
    }


# ==========================================
# CURRENT AUTHENTICATED USER
# ==========================================

@router.get("/me")
def get_my_account(
    current_user: dict = Depends(get_current_user)
):

    return {
        "success": True,
        "message": "Authenticated user retrieved successfully.",
        "user": current_user
    }
