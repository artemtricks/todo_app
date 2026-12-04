from app.models.category import CategoryORM
from sqlalchemy.orm import Session


class CategoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_all(self) -> list[CategoryORM]:
        return self.db.query(CategoryORM).all()

    def create(self, name: str, description: str) -> CategoryORM:
        new_category = CategoryORM(name=name, description=description)
        self.db.add(new_category)
        return new_category

    def get_by_id(self, category_id: str) -> CategoryORM | None:
        return self.db.query(CategoryORM).filter(CategoryORM.id == category_id).first()
