from unittest.mock import Mock

import pytest
from app.repository.category import CategoryRepository
from app.repository.tasks import TaskRepository
from app.service.category import CategoryService
from app.service.tasks import TaskService
from sqlalchemy.orm import Session


@pytest.fixture
def db_mock() -> Mock:
    return Mock(spec=Session)


@pytest.fixture
def task_repository_mock() -> Mock:
    return Mock(spec=TaskRepository)


@pytest.fixture
def task_service_mock(db_mock: Mock, task_repository_mock: Mock) -> TaskService:
    task_service = TaskService(db=db_mock)
    task_service.task_repository = task_repository_mock
    return task_service


@pytest.fixture
def category_repository_mock() -> Mock:
    return Mock(spec=CategoryRepository)


@pytest.fixture
def category_service_mock(
    db_mock: Mock, category_repository_mock: Mock
) -> CategoryService:
    category_service = CategoryService(db=db_mock)
    category_service.category_repository = category_repository_mock
    return category_service
