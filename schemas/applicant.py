
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class ApplicantBase(BaseModel):
    first_name: str = Field(min_length=2, max_length=100)
    last_name: str = Field(min_length=2, max_length=100)

    date_of_birth: date

    gender: Literal["Male", "Female", "Other"]

    nationality: str = Field(min_length=2, max_length=100)

    national_id: str | None = Field(
        default=None,
        max_length=100
    )

    email: EmailStr

    phone: str = Field(min_length=7, max_length=30)

    address: str = Field(min_length=3)

    city: str | None = Field(default=None, max_length=100)

    country: str = Field(min_length=2, max_length=100)

    @field_validator("date_of_birth")
    @classmethod
    def validate_birth_date(cls, value: date):
        if value >= date.today():
            raise ValueError("Date of birth must be in the past.")
        return value


class ApplicantCreate(ApplicantBase):
    password: str = Field(min_length=8, max_length=128)


class ApplicantUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    last_name: str | None = Field(default=None, min_length=2, max_length=100)
    phone: str | None = Field(default=None, min_length=7, max_length=30)
    address: str | None = None
    city: str | None = None
    country: str | None = None


class ApplicantResponse(ApplicantBase):
    id: int
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
