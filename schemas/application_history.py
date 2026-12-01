
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ApplicationHistoryResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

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
    bac_certificate_number: str | None = None

    status: str
    admission_comment: str | None = None

    submitted_at: datetime
    updated_at: datetime | None = None


class ApplicationStatusResponse(BaseModel):

    application_id: int
    application_number: str
    status: str
    admission_comment: str | None = None
    submitted_at: datetime
