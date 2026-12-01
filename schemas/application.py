
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ApplicationStatus = Literal[
    "Submitted",
    "Under Review",
    "Incomplete",
    "Accepted",
    "Rejected"
]


class ApplicationCreate(BaseModel):
    program_id: int = Field(gt=0)

    academic_year_id: int = Field(gt=0)

    bac_series: str = Field(min_length=1, max_length=50)

    bac_grade: Decimal = Field(
        ge=0,
        le=20,
        max_digits=4,
        decimal_places=2
    )

    bac_graduation_year: int = Field(
        ge=1950,
        le=2100
    )

    high_school_name: str = Field(
        min_length=2,
        max_length=200
    )

    bac_country: str = Field(
        min_length=2,
        max_length=100
    )

    bac_certificate_number: str | None = Field(
        default=None,
        max_length=100
    )


class ApplicationStatusUpdate(BaseModel):
    new_status: ApplicationStatus

    comment: str | None = None


class ApplicationResponse(BaseModel):
    id: int

    application_number: str

    applicant_id: int

    program_id: int

    academic_year_id: int

    bac_series: str

    bac_grade: Decimal

    bac_graduation_year: int

    high_school_name: str

    bac_country: str

    status: ApplicationStatus

    admission_comment: str | None = None

    submitted_at: datetime

    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
