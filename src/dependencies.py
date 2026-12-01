
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import text
from sqlalchemy.orm import Session

from db.database import get_db
from src.security import decode_access_token

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):

    token = credentials.credentials
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token."
        )

    user_id = payload.get("sub")
    role = payload.get("role")

    if not user_id or role not in ("student", "admin", "staff"):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token."
        )

    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid user identifier."
        )

    if role == "student":
        user = db.execute(
            text("""
                SELECT id, first_name, last_name,
                       email, is_active
                FROM applicants
                WHERE id = :id
            """),
            {"id": user_id}
        ).mappings().first()

    else:
        user = db.execute(
            text("""
                SELECT id, full_name, email,
                       role, is_active
                FROM staff_users
                WHERE id = :id
            """),
            {"id": user_id}
        ).mappings().first()

        if user and user["role"] != role:
            user = None

    if not user or not user["is_active"]:
        raise HTTPException(
            status_code=401,
            detail="User account not found or inactive."
        )

    return {
        **dict(user),
        "role": role
    }


def require_student(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "student":
        raise HTTPException(
            status_code=403,
            detail="Student access required."
        )

    return current_user


def require_staff(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ("admin", "staff"):
        raise HTTPException(
            status_code=403,
            detail="Staff access required."
        )

    return current_user


def require_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Administrator access required."
        )

    return current_user
