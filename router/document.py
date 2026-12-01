from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from fastapi.responses import FileResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from db.database import get_db
from src.dependencies import require_student, require_admin
from schemas.document import (
    DocumentResponse,
    DocumentVerificationUpdate
)

# Physical directory where uploaded documents are stored
DOCUMENTS_DIR = (
    Path(__file__).resolve().parent.parent
    / "uploads"
    / "documents"
)



router = APIRouter(
    prefix="/api/applicants",
    tags=["Document Management"]
)


# ==========================================
# LIST DOCUMENTS FOR AN APPLICATION
# ==========================================

@router.get(
    "/applications/{application_id}/documents",
    response_model=list[DocumentResponse],
    status_code=200
)
def get_application_documents(
    application_id: int,
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    # 1. Verify that the application belongs
    # to the authenticated student.

    application = db.execute(
        text("""
            SELECT id
            FROM applications
            WHERE id = :application_id
              AND applicant_id = :student_id
        """),
        {
            "application_id": application_id,
            "student_id": current_user["id"]
        }
    ).first()

    if not application:
        raise HTTPException(
            status_code=404,
            detail="Application not found."
        )

    # 2. Retrieve all documents belonging
    # to this application.

    documents = db.execute(
        text("""
            SELECT
                id,
                application_id,
                document_type,
                original_filename,
                file_url,
                mime_type,
                file_size,
                verification_status,
                uploaded_at
            FROM documents
            WHERE application_id = :application_id
            ORDER BY uploaded_at DESC
        """),
        {
            "application_id": application_id
        }
    ).mappings().all()

    # 3. Return the documents.

    return [dict(document) for document in documents]


# ==========================================
# DOWNLOAD APPLICATION DOCUMENT
# ==========================================

@router.get(
    "/applications/{application_id}/documents/{document_id}/download",
    status_code=200
)
def download_application_document(
    application_id: int,
    document_id: int,
    current_user: dict = Depends(require_student),
    db: Session = Depends(get_db)
):

    # 1. Find the document and verify ownership.
    # A student can only access their own documents.

    document = db.execute(
        text("""
            SELECT
                d.id,
                d.application_id,
                d.original_filename,
                d.file_url,
                d.mime_type
            FROM documents AS d
            INNER JOIN applications AS a
                ON a.id = d.application_id
            WHERE d.id = :document_id
              AND d.application_id = :application_id
              AND a.applicant_id = :student_id
        """),
        {
            "document_id": document_id,
            "application_id": application_id,
            "student_id": current_user["id"]
        }
    ).mappings().first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    # 2. Resolve the stored filename safely.
    # Do not trust a path supplied by the client.

    stored_filename = Path(
        document["file_url"]
    ).name

    if not stored_filename:
        raise HTTPException(
            status_code=404,
            detail="Document file not found."
        )

    file_path = (
        DOCUMENTS_DIR / stored_filename
    ).resolve()

    # 3. Prevent access outside the documents directory.

    if not file_path.is_relative_to(
        DOCUMENTS_DIR.resolve()
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid document path."
        )

    # 4. Check whether the physical file exists.

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="The document file does not exist on the server."
        )

    # 5. Return the file to the student.

    return FileResponse(
        path=str(file_path),
        media_type=document["mime_type"],
        filename=document["original_filename"],
        content_disposition_type="attachment"
    )



admin_router = APIRouter(
    prefix="/api/admin/documents",
    tags=["Administrator - Document Management"]
)


# ==========================================
# ADMIN: VIEW ALL DOCUMENTS
# ==========================================

@admin_router.get(
    "",
    response_model=list[DocumentResponse],
    status_code=200
)
def get_all_documents(
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):

    documents = db.execute(
        text("""
            SELECT
                id,
                application_id,
                document_type,
                original_filename,
                file_url,
                mime_type,
                file_size,
                verification_status,
                verification_comment,
                uploaded_at
            FROM documents
            ORDER BY uploaded_at DESC
        """)
    ).mappings().all()

    return [
        dict(document)
        for document in documents
    ]


# ==========================================
# ADMIN: VERIFY OR REJECT DOCUMENT
# ==========================================

@admin_router.patch(
    "/{document_id}/verification",
    response_model=DocumentResponse,
    status_code=200
)
def update_document_verification(
    document_id: int,
    data: DocumentVerificationUpdate,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):

    # A rejection must include an explanation.

    if (
        data.verification_status == "Rejected"
        and not (
            data.verification_comment
            and data.verification_comment.strip()
        )
    ):
        raise HTTPException(
            status_code=400,
            detail="A rejection reason is required."
        )

    # Update the document.

    try:
        result = db.execute(
            text("""
                UPDATE documents
                SET
                    verification_status = :verification_status,
                    verification_comment = :verification_comment
                WHERE id = :document_id
                RETURNING
                    id,
                    application_id,
                    document_type,
                    original_filename,
                    file_url,
                    mime_type,
                    file_size,
                    verification_status,
                    verification_comment,
                    uploaded_at
            """),
            {
                "document_id": document_id,
                "verification_status": data.verification_status,
                "verification_comment": (
                    data.verification_comment.strip()
                    if data.verification_comment
                    else None
                )
            }
        ).mappings().first()

        if not result:
            db.rollback()

            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        db.commit()

        return dict(result)

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        raise


# ==========================================
# ADMIN: DOWNLOAD ANY DOCUMENT
# ==========================================

@admin_router.get(
    "/{document_id}/download",
    status_code=200
)
def admin_download_document(
    document_id: int,
    current_user: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):

    document = db.execute(
        text("""
            SELECT
                original_filename,
                file_url,
                mime_type
            FROM documents
            WHERE id = :document_id
        """),
        {"document_id": document_id}
    ).mappings().first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    stored_filename = Path(
        document["file_url"]
    ).name

    if not stored_filename:
        raise HTTPException(
            status_code=404,
            detail="Document file not found."
        )

    file_path = (
        DOCUMENTS_DIR / stored_filename
    ).resolve()

    if not file_path.is_relative_to(
        DOCUMENTS_DIR.resolve()
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid document path."
        )

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document file does not exist."
        )

    return FileResponse(
        path=str(file_path),
        media_type=document["mime_type"],
        filename=document["original_filename"],
        content_disposition_type="attachment"
    )
