
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.database import get_db
from src.dependencies import require_student

from schemas.profile import (
    ProfileUpdate,
    ProfileResponse
)

from services.profile_service import (
    get_student_profile,
    update_student_profile
)


router = APIRouter(
    prefix="/api/applicants",
    tags=["Applicant Management"]
)


# ==========================================
# VIEW STUDENT PROFILE
# ==========================================

@router.get("/me", response_model=ProfileResponse)
def view_profile(
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    return get_student_profile(
        db,
        current_user["id"]
    )


# ==========================================
# UPDATE STUDENT PROFILE
# ==========================================

@router.patch("/me", response_model=ProfileResponse)
def update_profile(
    data: ProfileUpdate,
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    updated_data = data.model_dump(exclude_unset=True)

    return update_student_profile(
        db,
        current_user["id"],
        updated_data
    )
