from app.core.config import get_setting
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

settings = get_setting()
engine = create_engine(settings.DATABASE_URL, echo=True)

SessionLocal = sessionmaker(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
