from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os

load_dotenv()


# ============================================================
# DATABASE CONFIGURATION
# ============================================================

# For deployment:
# DATABASE_URL will contain the Supabase PostgreSQL URL.
#
# For local development:
# DATABASE_URL can be omitted and the existing MySQL variables
# will be used.


DATABASE_URL = os.getenv("DATABASE_URL")


# ============================================================
# POSTGRESQL (DEPLOYMENT)
# ============================================================

if DATABASE_URL:

    # Supabase usually gives:
    # postgresql://...
    #
    # SQLAlchemy with psycopg2 uses:
    # postgresql+psycopg2://...

    if DATABASE_URL.startswith("postgresql://"):

        DATABASE_URL = DATABASE_URL.replace(
            "postgresql://",
            "postgresql+psycopg2://",
            1
        )

    elif DATABASE_URL.startswith("postgres://"):

        DATABASE_URL = DATABASE_URL.replace(
            "postgres://",
            "postgresql+psycopg2://",
            1
        )


# ============================================================
# MYSQL (LOCAL DEVELOPMENT)
# ============================================================

else:

    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_HOST = os.getenv("DB_HOST")
    DB_PORT = os.getenv("DB_PORT")
    DB_NAME = os.getenv("DB_NAME")

    if not all([
        DB_USER,
        DB_PASSWORD,
        DB_HOST,
        DB_PORT,
        DB_NAME
    ]):
        raise RuntimeError(
            "Database configuration is missing. "
            "Set DATABASE_URL or the MySQL DB_* variables."
        )

    DB_PASSWORD = quote_plus(DB_PASSWORD)

    DATABASE_URL = (
        f"mysql+pymysql://"
        f"{DB_USER}:{DB_PASSWORD}@"
        f"{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )


# ============================================================
# SQLALCHEMY ENGINE
# ============================================================

connect_args = {}

if DATABASE_URL.startswith("postgresql+psycopg2://"):

    connect_args = {
        "sslmode": "require"
    }


engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True
)


# ============================================================
# SESSION
# ============================================================

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# ============================================================
# BASE
# ============================================================

Base = declarative_base()


# ============================================================
# DATABASE DEPENDENCY
# ============================================================

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()