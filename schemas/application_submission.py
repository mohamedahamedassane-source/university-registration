
from decimal import Decimal

from pydantic import BaseModel, Field, ConfigDict


class ApplicationSubmission(BaseModel):

    model_config = ConfigDict(extra="forbid")

    academic_year_id: int = Field(gt=0)
    program_id: int = Field(gt=0)

    bac_series: str = Field(min_length=1, max_length=100)
    bac_grade: Decimal = Field(ge=0, le=20)

    bac_graduation_year: int = Field(
        ge=1950,
        le=2100
    )

    high_school_name: str = Field(
        min_length=2,
        max_length=255
    )

    bac_country: str = Field(
        min_length=2,
        max_length=100
    )

    bac_certificate_number: str | None = Field(
        default=None,
        max_length=100
    )
