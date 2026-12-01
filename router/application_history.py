
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from db.database import get_db
from src.dependencies import require_student

from schemas.application_history import (
    ApplicationHistoryResponse,
    ApplicationStatusResponse
)

from services.application_history_service import (
    get_student_applications,
    get_student_application,
    get_student_application_status
)


router = APIRouter(
    prefix="/api/applicants",
    tags=["Application History"]
)


# ==========================================
# VIEW ALL STUDENT APPLICATIONS
# ==========================================

@router.get(
    "/my-applications",
    response_model=list[ApplicationHistoryResponse]
)
def view_my_applications(
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    return get_student_applications(
        db,
        current_user["id"]
    )


# ==========================================
# VIEW ONE APPLICATION
# ==========================================

@router.get(
    "/my-applications/{application_id}",
    response_model=ApplicationHistoryResponse
)
def view_application_details(
    application_id: int,
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    return get_student_application(
        db,
        current_user["id"],
        application_id
    )


# ==========================================
# CHECK APPLICATION STATUS
# ==========================================

@router.get(
    "/my-applications/{application_id}/status",
    response_model=ApplicationStatusResponse
)
def view_application_status(
    application_id: int,
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    return get_student_application_status(
        db,
        current_user["id"],
        application_id
    )
