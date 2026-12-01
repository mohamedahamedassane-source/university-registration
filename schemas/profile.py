
from datetime import date

from pydantic import BaseModel, Field, ConfigDict


class ProfileUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    first_name: str | None = Field(default=None, min_length=2, max_length=100)
    last_name: str | None = Field(default=None, min_length=2, max_length=100)
    date_of_birth: date | None = None
    gender: str | None = None
    nationality: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=30)
    address: str | None = None
    city: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, max_length=100)


class ProfileResponse(BaseModel):

    id: int
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str
    nationality: str
    email: str
    phone: str
    address: str | None
    city: str
    country: str
    is_active: bool
