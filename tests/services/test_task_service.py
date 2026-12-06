from unittest.mock import Mock

import pytest

from app.models.tasks import TaskORM
from app.schemas.task import TaskSchema, TaskUpdateSchema
from app.service.tasks import TaskService


def test_task_list_return_pydantic_model(
    task_service_mock: TaskService, task_repository_mock: Mock
) -> None:
    task_repository_mock.get_all.return_value = [
        TaskORM(id="Task-01", title="Todo", completed=False, category_id="category-01"),
        TaskORM(id="Task-02", title="Buy", completed=True, category_id="category-02"),
    ]

    result = task_service_mock.list_tasks()
    assert result == [
        TaskSchema(
            id="Task-01", title="Todo", completed=False, category_id="category-01"
        ),
        TaskSchema(
            id="Task-02", title="Buy", completed=True, category_id="category-01"
        ),
    ]


def test_create_task_commit_created_task(
    task_service_mock: TaskService, task_repository_mock: Mock, db_mock: Mock
) -> None:
    created_task = TaskORM(
        id="Task-01", title="Todo", completed=False, category_id="category-01"
    )

    task_repository_mock.create.return_value = created_task
    result = task_service_mock.create_task(title="Todo", category_id="category-01")

    task_repository_mock.create.assert_called_once_with(
        title="Todo", category_id="category-01"
    )
    db_mock.commit.assert_called_once_with()
    assert result.model_dump() == {
        "title": "Todo",
        "category_id": "category-01",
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
    task = TaskORM(id="task-1", title="Старая задача", completed=False)
    task_repository_mock.get_by_id.return_value = task

    result = task_service_mock.update_task("task-1", payload)

    task_repository_mock.get_by_id.assert_called_once_with(task_id="task-1")
    db_mock.commit.assert_called_once_with()
    assert result.model_dump() == {
        "id": "task-1",
        "title": expected_title,
        "completed": expected_completed,
    }
