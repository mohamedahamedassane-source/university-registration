
import sys
from pathlib import Path

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from getpass import getpass

from sqlalchemy import text

from db.database import SessionLocal
from src.security import hash_password


def create_first_admin():

    print("\n=== CREATE ADMINISTRATOR ACCOUNT ===\n")

    full_name = input("Administrator full name: ").strip()
    email = input("Administrator email: ").strip().lower()

    password = getpass("Administrator password: ")
    confirm_password = getpass("Confirm password: ")

    if not full_name or not email:
        print("Error: Name and email are required.")
        return

    if len(password) < 8:
        print("Error: Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    db = SessionLocal()

    try:
        existing_user = db.execute(
            text("""
                SELECT id
                FROM staff_users
                WHERE LOWER(email) = LOWER(:email)
            """),
            {"email": email}
        ).first()

        if existing_user:
            print("Error: This email is already registered.")
            return

        password_hash = hash_password(password)

        result = db.execute(
            text("""
                INSERT INTO staff_users (
                    full_name,
                    email,
                    password_hash,
                    role,
                    is_active
                )
                VALUES (
                    :full_name,
                    :email,
                    :password_hash,
                    'admin',
                    TRUE
                )
                RETURNING id, full_name, email, role, is_active
            """),
            {
                "full_name": full_name,
                "email": email,
                "password_hash": password_hash
            }
        ).mappings().first()

        db.commit()

        print("\nAdministrator created successfully!")
        print("-----------------------------------")
        print(f"ID: {result['id']}")
        print(f"Name: {result['full_name']}")
        print(f"Email: {result['email']}")
        print(f"Role: {result['role']}")
        print(f"Active: {result['is_active']}")

    except Exception as error:
        db.rollback()
        print(f"\nError creating administrator: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    create_first_admin()
