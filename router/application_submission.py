
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from db.database import get_db
from src.dependencies import require_student

from schemas.application_submission import ApplicationSubmission
from schemas.application_history import ApplicationHistoryResponse

from services.application_submission_service import (
    submit_university_application
)


router = APIRouter(
    prefix="/api/applicants",
    tags=["University Application Submission"]
)


# ==========================================
# SUBMIT UNIVERSITY APPLICATION
# ==========================================

@router.post(
    "/applications",
    response_model=ApplicationHistoryResponse,
    status_code=status.HTTP_201_CREATED
)
def submit_application(
    data: ApplicationSubmission,
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    return submit_university_application(
        db=db,
        student_id=current_user["id"],
        application_data=data.model_dump()
    )
