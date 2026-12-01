
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Local document storage
DOCUMENT_STORAGE = PROJECT_ROOT / "uploads" / "documents"


def save_application_document(
    db: Session,
    student_id: int,
    application_id: int,
    document_type: str,
    original_filename: str,
    mime_type: str,
    file_content: bytes,
    extension: str
):

    # 1. Verify that the application belongs to the student.

    application = db.execute(
        text("""
            SELECT id
            FROM applications
            WHERE id = :application_id
              AND applicant_id = :student_id
        """),
        {
            "application_id": application_id,
            "student_id": student_id
        }
    ).first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found."
        )

    # 2. Create the storage directory.

    DOCUMENT_STORAGE.mkdir(
        parents=True,
        exist_ok=True
    )

    # 3. Generate a unique filename.

    stored_filename = f"{uuid4().hex}{extension}"

    file_path = DOCUMENT_STORAGE / stored_filename

    # Relative path stored in Neon.
    file_url = f"uploads/documents/{stored_filename}"

    # 4. Save the physical file.

    try:
        with file_path.open("xb") as uploaded_file:
            uploaded_file.write(file_content)

    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to save the uploaded document."
        ) from error

    # 5. Insert document metadata into Neon.

    try:

        result = db.execute(
            text("""
                INSERT INTO documents (
                    application_id,
                    document_type,
                    original_filename,
                    file_url,
                    mime_type,
                    file_size
                )
                VALUES (
                    :application_id,
                    :document_type,
                    :original_filename,
                    :file_url,
                    :mime_type,
                    :file_size
                )
                RETURNING
                    id,
                    application_id,
                    document_type,
                    original_filename,
                    file_url,
                    mime_type,
                    file_size,
                    verification_status,
                    uploaded_at
            """),
            {
                "application_id": application_id,
                "document_type": document_type,
                "original_filename": original_filename,
                "file_url": file_url,
                "mime_type": mime_type,
                "file_size": len(file_content)
            }
        ).mappings().first()

        db.commit()

        return dict(result)

    except Exception:

        db.rollback()

        # Remove the physical file if database insertion fails.
        file_path.unlink(missing_ok=True)

        raise
