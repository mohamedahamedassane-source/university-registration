
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


DocumentStatus = Literal[
    "Pending",
    "Verified",
    "Rejected"
]


class DocumentResponse(BaseModel):
    id: int
    application_id: int
    document_type: str
    original_filename: str
    file_url: str
    mime_type: str
    file_size: int
    verification_status: DocumentStatus
    verification_comment: str | None = None
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentVerificationUpdate(BaseModel):
    verification_status: DocumentStatus

    verification_comment: str | None = Field(
        default=None,
        max_length=1000
    )

    "Verified",
    "Rejected"



class DocumentResponse(BaseModel):
    id: int
    application_id: int
    document_type: str
    original_filename: str
    file_url: str
    mime_type: str
    file_size: int
    verification_status: DocumentStatus
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentVerificationUpdate(BaseModel):
    verification_status: DocumentStatus
