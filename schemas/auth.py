
from pydantic import BaseModel, EmailStr, Field

from schemas.applicant import ApplicantCreate


class RegisterRequest(ApplicantCreate):
    pass


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class AuthResponse(BaseModel):
    message: str
    user: dict
    access_token: str
    token_type: str = "bearer"
