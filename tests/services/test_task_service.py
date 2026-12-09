from unittest.mock import Mock

import pytest

from app.models.category import CategoryORM
from app.models.tasks import TaskORM
from app.schemas.category import CategorySchema
from app.schemas.task import TaskSchema, TaskUpdateSchema
from app.service.tasks import TaskService


def test_task_list_return_pydantic_model(
    task_service_mock: TaskService,
    task_repository_mock: Mock,
    category_repository_mock: Mock,
) -> None:
    category_repository_mock.get_by_id.return_value = Mock()
    categories_01 = CategoryORM(
        id="category-01", name="other", description="Описания нет"
    )

    categories_02 = CategoryORM(
        id="category-02", name="other", description="Описания нет"
    )
    task_repository_mock.get_all.return_value = [
        TaskORM(
            id="Task-01",
            title="Todo",
            completed=False,
            categories=categories_01,
        ),
        TaskORM(
            id="Task-02",
            title="Buy",
            completed=True,
            categories=categories_02,
        ),
    ]

    result = task_service_mock.list_tasks()
    assert result == [
        TaskSchema(
            id="Task-01",
            title="Todo",
            completed=False,
            categories=CategorySchema.model_validate(categories_01),
        ),
        TaskSchema(
            id="Task-02",
            title="Buy",
            completed=True,
            categories=CategorySchema.model_validate(categories_02),
        ),
    ]


def test_create_task_commit_created_task(
    task_service_mock: TaskService,
    task_repository_mock: Mock,
    category_repository_mock: Mock,
    db_mock: Mock,
) -> None:
    categories_01 = CategoryORM(
        id="category-01", name="other", description="Описания нет"
    )
    created_task = TaskORM(
        id="Task-01", title="Todo", completed=False, categories=categories_01
    )
    category_repository_mock.get_by_id.return_value = Mock()
    task_repository_mock.create.return_value = created_task
    result = task_service_mock.create_task(title="Todo", category_id="category-01")

    task_repository_mock.create.assert_called_once_with(
        title="Todo", category_id="category-01"
    )
    db_mock.commit.assert_called_once_with()
    assert result.model_dump() == {
        "id": "Task-01",
        "title": "Todo",
        "categories": CategorySchema.model_validate(categories_01).model_dump(),
        "completed": False,
    }


@pytest.mark.parametrize(
    ("payload", "expected_title", "expected_completed"),
    [
        pytest.param(
            TaskUpdateSchema(title="Обновить заголовок"),  # payload
            "Обновить заголовок",  # expected_title
            False,  # expected_completed
        ),
        pytest.param(
            TaskUpdateSchema(completed=True),  # payload
            "Старая задача",  # expected_title
            True,  # expected_completed
        ),
        pytest.param(
            TaskUpdateSchema(title="Готово", completed=True),  # payload
            "Готово",  # expected_title
            True,  # expected_completed
        ),
    ],
)
def test_update_task_updates_only_passed_fields(
    task_service_mock: TaskService,
    db_mock: Mock,
    task_repository_mock: Mock,
    payload: TaskUpdateSchema,
    expected_title: str,
    expected_completed: bool,
) -> None:
    categories_01 = CategoryORM(
        id="category-01", name="other", description="Описания нет"
    )
    task = TaskORM(
        id="task-1", title="Старая задача", completed=False, categories=categories_01
    )
    task_repository_mock.get_by_id.return_value = task

    result = task_service_mock.update_task("task-1", payload)
    print(type(result.categories), ["TEST"])
    task_repository_mock.get_by_id.assert_called_once_with("task-1")
    db_mock.commit.assert_called_once_with()

    assert result.model_dump() == {
        "id": "task-1",
        "title": expected_title,
        "completed": expected_completed,
        "categories": CategorySchema.model_validate(categories_01).model_dump(),
    }
