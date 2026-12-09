from typing import Any
from unittest.mock import Mock, patch

import pytest
from sqlalchemy.orm import Session

from app.repository.category import CategoryRepository
from app.repository.tasks import TaskRepository
from app.service.category import CategoryService
from app.service.tasks import TaskService


@pytest.fixture
def redis_cache_mock() -> Any:
    with patch("app.service.tasks.RedisCacheBackend") as mock:
        mock.return_value.get.return_value = None
        yield mock.return_value


@pytest.fixture
def db_mock() -> Mock:
    return Mock(spec=Session)


@pytest.fixture
def task_repository_mock() -> Mock:
    return Mock(spec=TaskRepository)


@pytest.fixture
def task_service_mock(
    db_mock: Mock,
    task_repository_mock: Mock,
    category_repository_mock: Mock,
    redis_cache_mock,
) -> TaskService:
    with (
        patch("app.service.tasks.TaskRepository") as task_repo,
        patch("app.service.category.CategoryRepository") as category_repo,
    ):
        task_repo.return_value = task_repository_mock
        category_repo.return_value = category_repository_mock
        task_service = TaskService(db=db_mock)

        return task_service


@pytest.fixture
def category_repository_mock() -> Mock:
    return Mock(spec=CategoryRepository)


@pytest.fixture
def category_service_mock(
    db_mock: Mock,
    category_repository_mock: Mock,
) -> CategoryService:
    with patch("app.service.category.CategoryRepository") as category_repo:
        category_repo.return_value = category_repository_mock
        category_service = CategoryService(db=db_mock)

        return category_service
