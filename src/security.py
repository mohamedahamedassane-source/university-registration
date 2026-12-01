
import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError
from jose import jwt, JWTError

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is missing from .env")

if ALGORITHM != "HS256":
    raise RuntimeError("Unsupported JWT algorithm configuration.")

password_hasher = PasswordHasher()


# Hash a password before storing it
def hash_password(password: str) -> str:
    return password_hasher.hash(password)


# Verify a password against its stored hash
def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


# Create a JWT access token
def create_access_token(
    applicant_id: int,
    role: str = "student"
) -> str:

    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(applicant_id),
        "role": role,
        "exp": expiration,
        "iat": datetime.now(timezone.utc)
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# Decode and verify a JWT token
def decode_access_token(token: str):
    try:
        return jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )
    except JWTError:
        return None
