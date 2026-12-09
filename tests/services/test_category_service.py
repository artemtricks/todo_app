from unittest.mock import Mock

from app.models.category import CategoryORM
from app.schemas.category import CategorySchema
from app.service.category import CategoryService


def test_category_list_return_pydantic_model(
    category_service_mock: CategoryService,
    category_repository_mock: Mock,
) -> None:

    category_repository_mock.get_all.return_value = [
        CategoryORM(
            id="Category-01",
            name="Другое",
            description="Нет описания",
        ),
        CategoryORM(
            id="Category-02",
            name="Домашние дела",
            description="Нет описания",
        ),
    ]

    result = category_service_mock.get_all()
    assert result == [
        CategorySchema(
            id="Category-01",
            name="Другое",
            description="Нет описания",
        ),
        CategorySchema(
            id="Category-02",
            name="Домашние дела",
            description="Нет описания",
        ),
    ]


def test_category_create(
    category_service_mock: CategoryService,
    category_repository_mock: Mock,
    db_mock: Mock,
) -> None:
    create_category = CategorySchema(
        id="Category-01", name="Другое", description="Нет описания"
    )

    category_repository_mock.create.return_value = create_category

    result = category_service_mock.create(name="Другое", description="Нет описания")
    category_repository_mock.create.assert_called_once_with(
        name="Другое", description="Нет описания"
    )

    db_mock.commit.assert_called_once_with()
    assert result.model_dump() == {
        "id": "Category-01",
        "name": "Другое",
        "description": "Нет описания",
    }
