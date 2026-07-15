# pyrefly: ignore [missing-import]
from sqlalchemy import create_engine
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import sessionmaker
# pyrefly: ignore [missing-import]
from sqlalchemy_utils import create_database, database_exists

from models.base import Base

DATABASE_URL = "mysql+pymysql://root:23062007@localhost/test"

engine = create_engine(DATABASE_URL)

LocalSession = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def get_db():
    db = LocalSession()
    try:
        with db.begin():
            yield db
    finally:
        db.close()


def create_tables():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)


if not database_exists(DATABASE_URL):
    create_database(DATABASE_URL)
