
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from db.database import get_db

router = APIRouter(
    prefix="/api/programs",
    tags=["University Programs"]
)


@router.get("/")
def get_programs(db: Session = Depends(get_db)):
    """
    Retrieve all university programs.
    """

    try:
        result = db.execute(
            text("SELECT fc_get_programs()")
        )

        programs = result.scalar()

        return {
            "success": True,
            "message": "University programs retrieved successfully.",
            "data": programs
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Could not retrieve programs: {str(error)}"
        )


@router.get("/tested")
def program_router_health():
    return {
        "success": True,
        "message": "Program router is working."
    }
