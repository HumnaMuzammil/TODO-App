import pytest
from todo_console.repositories.task_repository import TaskRepository
from todo_console.services.task_service import TaskService


@pytest.fixture
def repository():
    return TaskRepository()


@pytest.fixture
def service(repository):
    return TaskService(repository)
