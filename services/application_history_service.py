
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session


def get_student_applications(
    db: Session,
    student_id: int
):

    result = db.execute(
        text("""
            SELECT
                id,
                application_number,
                applicant_id,
                program_id,
                academic_year_id,
                bac_series,
                bac_grade,
                bac_graduation_year,
                high_school_name,
                bac_country,
                bac_certificate_number,
                status,
                admission_comment,
                submitted_at,
                updated_at
            FROM applications
            WHERE applicant_id = :student_id
            ORDER BY submitted_at DESC
        """),
        {"student_id": student_id}
    )

    applications = result.mappings().all()

    return [dict(application) for application in applications]


def get_student_application(
    db: Session,
    student_id: int,
    application_id: int
):

    application = db.execute(
        text("""
            SELECT
                id,
                application_number,
                applicant_id,
                program_id,
                academic_year_id,
                bac_series,
                bac_grade,
                bac_graduation_year,
                high_school_name,
                bac_country,
                bac_certificate_number,
                status,
                admission_comment,
                submitted_at,
                updated_at
            FROM applications
            WHERE id = :application_id
              AND applicant_id = :student_id
        """),
        {
            "application_id": application_id,
            "student_id": student_id
        }
    ).mappings().first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found."
        )

    return dict(application)


def get_student_application_status(
    db: Session,
    student_id: int,
    application_id: int
):

    application = db.execute(
        text("""
            SELECT
                id,
                application_number,
                status,
                admission_comment,
                submitted_at
            FROM applications
            WHERE id = :application_id
              AND applicant_id = :student_id
        """),
        {
            "application_id": application_id,
            "student_id": student_id
        }
    ).mappings().first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found."
        )

    return dict(application)
