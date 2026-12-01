
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session


def get_student_profile(db: Session, student_id: int):

    student = db.execute(
        text("""
            SELECT
                id,
                first_name,
                last_name,
                date_of_birth,
                gender,
                nationality,
                email,
                phone,
                address,
                city,
                country,
                is_active
            FROM applicants
            WHERE id = :student_id
        """),
        {"student_id": student_id}
    ).mappings().first()

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    return dict(student)


def update_student_profile(
    db: Session,
    student_id: int,
    update_data: dict
):

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one field to update."
        )

    # Fields that cannot be set to NULL
    required_fields = {
        "first_name",
        "last_name",
        "date_of_birth",
        "gender",
        "nationality",
        "country"
    }

    for field in required_fields:
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be empty."
            )

    # Remove whitespace from string values
    for key, value in update_data.items():
        if isinstance(value, str):
            update_data[key] = value.strip()

    # Build a parameterized UPDATE query
    assignments = ", ".join(
        f"{column} = :{column}"
        for column in update_data
    )

    query = text(f"""
        UPDATE applicants
        SET {assignments},
            updated_at = NOW()
        WHERE id = :student_id
          AND is_active = TRUE
        RETURNING id
    """)

    try:
        result = db.execute(
            query,
            {
                **update_data,
                "student_id": student_id
            }
        )

        updated = result.first()

        if not updated:
            db.rollback()
            raise HTTPException(
                status_code=404,
                detail="Active student account not found."
            )

        db.commit()

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise

    return get_student_profile(db, student_id)
