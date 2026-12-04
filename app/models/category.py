from app.models.base import Base
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column


class CategoryORM(Base):
    __tablename__ = "categories"
    name: Mapped[str]
    description: Mapped[str] = mapped_column(String(500), nullable=False)
