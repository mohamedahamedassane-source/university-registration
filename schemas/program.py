
from pydantic import BaseModel, ConfigDict, Field


class ProgramBase(BaseModel):
    code: str = Field(min_length=2, max_length=30)

    name: str = Field(min_length=2, max_length=150)

    faculty: str = Field(min_length=2, max_length=150)

    department: str = Field(min_length=2, max_length=150)

    degree_level: str = Field(
        default="Bachelor",
        max_length=50
    )

    duration_years: int = Field(default=3, gt=0)

    minimum_bac_grade: float | None = Field(
        default=None,
        ge=0,
        le=20
    )

    description: str | None = None


class ProgramCreate(ProgramBase):
    pass


class ProgramResponse(ProgramBase):
    id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
