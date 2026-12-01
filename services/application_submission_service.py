
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session


def submit_university_application(
    db: Session,
    student_id: int,
    application_data: dict
):

    try:
        # 1. Lock the student record.
        # This also prevents simultaneous duplicate submissions
        # from the same student.

        student = db.execute(
            text("""
                SELECT id
                FROM applicants
                WHERE id = :student_id
                  AND is_active = TRUE
                FOR UPDATE
            """),
            {"student_id": student_id}
        ).first()

        if not student:
            raise HTTPException(
                status_code=404,
                detail="Active student account not found."
            )

        # 2. Verify that the academic year exists
        # and registration is open.

        academic_year = db.execute(
            text("""
                SELECT id, name
                FROM academic_years
                WHERE id = :academic_year_id
                  AND registration_open = TRUE
                  AND CURRENT_DATE BETWEEN start_date AND end_date
                FOR SHARE
            """),
            {
                "academic_year_id":
                    application_data["academic_year_id"]
            }
        ).mappings().first()

        if not academic_year:
            raise HTTPException(
                status_code=400,
                detail="Registration is not open for the selected academic year."
            )

        # 3. Verify that the program exists and is active.

        program = db.execute(
            text("""
                SELECT
                    id,
                    name,
                    minimum_bac_grade
                FROM programs
                WHERE id = :program_id
                  AND is_active = TRUE
                FOR SHARE
            """),
            {
                "program_id": application_data["program_id"]
            }
        ).mappings().first()

        if not program:
            raise HTTPException(
                status_code=404,
                detail="The selected program is unavailable."
            )

        # 4. Verify the Baccalaureate grade.

        minimum_grade = program["minimum_bac_grade"]
        bac_grade = application_data["bac_grade"]

        if minimum_grade is not None and bac_grade < minimum_grade:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"Your Baccalaureate grade is below "
                    f"the minimum required grade of {minimum_grade}."
                )
            )

        # 5. Prevent duplicate applications
        # for the same program and academic year.

        existing_application = db.execute(
            text("""
                SELECT id
                FROM applications
                WHERE applicant_id = :student_id
                  AND program_id = :program_id
                  AND academic_year_id = :academic_year_id
            """),
            {
                "student_id": student_id,
                "program_id": application_data["program_id"],
                "academic_year_id": application_data["academic_year_id"]
            }
        ).first()

        if existing_application:
            raise HTTPException(
                status_code=409,
                detail="You have already applied to this program for this academic year."
            )

        # 6. Generate a unique application reference.

        application_number = (
            f"APP-{datetime.now(timezone.utc).year}-"
            f"{uuid4().hex[:10].upper()}"
        )

        # 7. Insert the application into Neon.

        result = db.execute(
            text("""
                INSERT INTO applications (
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
                )
                VALUES (
                    :application_number,
                    :student_id,
                    :program_id,
                    :academic_year_id,
                    :bac_series,
                    :bac_grade,
                    :bac_graduation_year,
                    :high_school_name,
                    :bac_country,
                    :bac_certificate_number,
                    'Submitted',
                    NULL,
                    NOW(),
                    NOW()
                )
                RETURNING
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
            """),
            {
                "application_number": application_number,
                "student_id": student_id,
                **application_data
            }
        ).mappings().first()

        db.commit()

        return dict(result)

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise
