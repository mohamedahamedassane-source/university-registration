
import json

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.security import hash_password, verify_password


def register_student(db: Session, student_data: dict):

    email = student_data["email"].strip().lower()
    national_id = student_data.get("national_id")

    # Check whether the email is already registered
    existing_email = db.execute(
        text("""
            SELECT id
            FROM applicants
            WHERE LOWER(email) = :email
        """),
        {"email": email}
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=409,
            detail="This email address is already registered."
        )

    # Check national ID if provided
    if national_id:
        existing_id = db.execute(
            text("""
                SELECT id
                FROM applicants
                WHERE national_id = :national_id
            """),
            {"national_id": national_id}
        ).first()

        if existing_id:
            raise HTTPException(
                status_code=409,
                detail="This national ID is already registered."
            )

    # Hash the password
    password = student_data.pop("password")
    student_data["email"] = email
    student_data["password_hash"] = hash_password(password)

    # Prepare JSON for the PostgreSQL procedure
    payload = json.dumps(student_data, default=str)

    try:
        # Execute the existing Neon procedure
        db.execute(
            text("""
                CALL public.sp_add_applicant(
                    CAST(:payload AS JSONB)
                )
            """),
            {"payload": payload}
        )

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email or national ID is already registered."
        )

    except Exception:
        db.rollback()
        raise

    # Retrieve the newly created student
    student = db.execute(
        text("""
            SELECT
                id,
                first_name,
                last_name,
                email,
                phone,
                country,
                is_active,
                created_at
            FROM applicants
            WHERE LOWER(email) = :email
        """),
        {"email": email}
    ).mappings().first()

    if not student:
        raise HTTPException(
            status_code=500,
            detail="Student account was created but could not be retrieved."
        )

    return dict(student)


def authenticate_student(db: Session, email: str, password: str):

    student = db.execute(
        text("""
            SELECT id, first_name, last_name,
                   email, password_hash, is_active
            FROM applicants
            WHERE LOWER(email) = :email
        """),
        {"email": email.strip().lower()}
    ).mappings().first()

    if not student:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    if not student["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive."
        )

    if not verify_password(password, student["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    return {
        "id": student["id"],
        "first_name": student["first_name"],
        "last_name": student["last_name"],
        "email": student["email"],
        "role": "student"
    }


def authenticate_staff(db: Session, email: str, password: str):

    staff = db.execute(
        text("""
            SELECT id, full_name, email,
                   password_hash, role, is_active
            FROM staff_users
            WHERE LOWER(email) = :email
        """),
        {"email": email.strip().lower()}
    ).mappings().first()

    if not staff:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    if not staff["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="Your staff account is inactive."
        )

    if not verify_password(password, staff["password_hash"]):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    return {
        "id": staff["id"],
        "full_name": staff["full_name"],
        "email": staff["email"],
        "role": staff["role"]
    }
