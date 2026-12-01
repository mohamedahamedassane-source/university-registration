
import os
import json

from sqlalchemy import text
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Load environment variables
load_dotenv()

# Read the Neon connection string
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError(
        "DATABASE_URL is missing. Check your .env file."
    )
# """
# # Use the Psycopg 3 SQLAlchemy driver
# if DATABASE_URL.startswith("postgresql://"):
#     DATABASE_URL = DATABASE_URL.replace(
#         "postgresql://",
#         "postgresql+psycopg://",
#         1
#     )
# """
# Create the database engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    connect_args={
        "connect_timeout": 10
    }
)

# Test database connection
def test_database_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database(), NOW()")
            )

            database_name, server_time = result.fetchone()

            return {
                "status": "connected",
                "database": database_name,
                "server_time": str(server_time)
            }

    except Exception as error:
        return {
            "status": "error",
            "message": str(error)
        }


# Create a session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Get a database session
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Execute a PostgreSQL function returning JSONB
def execute_json_function(db, function_sql, parameters=None):
    result = db.execute(
        text(function_sql),
        parameters or {}
    )

    return result.scalar()


# Execute a PostgreSQL procedure with JSONB input
def execute_json_procedure(db, procedure_name, data):
    allowed_procedures = {
        "sp_add_applicant",
        "sp_update_applicant",
        "sp_add_program",
        "sp_add_academic_year",
        "sp_add_application",
        "sp_add_document",
        "sp_update_application_status"
    }

    if procedure_name not in allowed_procedures:
        raise ValueError("Invalid database procedure.")

    try:
        payload = json.dumps(data)

        db.execute(
            text(
                f"CALL {procedure_name}(CAST(:payload AS JSONB))"
            ),
            {"payload": payload}
        )

        db.commit()

    except Exception:
        db.rollback()
        raise
