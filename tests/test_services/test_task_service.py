import pytest
from todo_console.models.task import Task
from todo_console.services.task_service import TaskService
from todo_console.repositories.task_repository import TaskRepository


class TestTaskService:
    """Tests for TaskService."""

    def test_add_task_success(self):
        """Test adding a task with valid description."""
        repo = TaskRepository()
        service = TaskService(repo)
        task = service.add_task("Buy groceries")
        assert task.id == 1
        assert task.description == "Buy groceries"
        assert task.is_complete is False

    def test_add_task_empty(self):
        """Test that empty description raises ValueError."""
        repo = TaskRepository()
        service = TaskService(repo)
        with pytest.raises(ValueError) as exc_info:
            service.add_task("")
        assert "cannot be empty" in str(exc_info.value)

    def test_add_task_whitespace(self):
        """Test that whitespace-only raises ValueError."""
        repo = TaskRepository()
        service = TaskService(repo)
        with pytest.raises(ValueError) as exc_info:
            service.add_task("   ")
        assert "cannot be empty" in str(exc_info.value)

    def test_get_all_tasks_empty(self):
        """Test get_all_tasks returns empty list."""
        repo = TaskRepository()
        service = TaskService(repo)
        assert service.get_all_tasks() == []

    def test_get_all_tasks_with_items(self):
        """Test get_all_tasks returns all tasks."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Task 1")
        service.add_task("Task 2")
        tasks = service.get_all_tasks()
        assert len(tasks) == 2

    def test_update_task_success(self):
        """Test updating task description."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Buy groceris")
        updated = service.update_task(1, "Buy groceries")
        assert updated.description == "Buy groceries"
        assert updated.is_complete is False  # Status unchanged

    def test_update_task_empty_keeps_original(self):
        """Test that empty update preserves original description."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Original description")
        updated = service.update_task(1, "")
        assert updated.description == "Original description"

    def test_update_task_whitespace_keeps_original(self):
        """Test that whitespace update preserves original."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Original description")
        updated = service.update_task(1, "   ")
        assert updated.description == "Original description"

    def test_update_task_not_found(self):
        """Test update raises ValueError for non-existent task."""
        repo = TaskRepository()
        service = TaskService(repo)
        with pytest.raises(ValueError) as exc_info:
            service.update_task(999, "New description")
        assert "not found" in str(exc_info.value)

    def test_delete_task_success(self):
        """Test deleting a task."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Task to delete")
        result = service.delete_task(1)
        assert result is True
        assert service.count() == 0

    def test_delete_task_not_found(self):
        """Test delete returns False for non-existent task."""
        repo = TaskRepository()
        service = TaskService(repo)
        result = service.delete_task(999)
        assert result is False

    def test_toggle_task_incomplete_to_complete(self):
        """Test toggling incomplete to complete."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Test task")
        toggled = service.toggle_task(1)
        assert toggled.is_complete is True

    def test_toggle_task_complete_to_incomplete(self):
        """Test toggling complete to incomplete."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Test task")
        service.toggle_task(1)  # Mark complete
        toggled = service.toggle_task(1)  # Toggle back
        assert toggled.is_complete is False

    def test_toggle_task_not_found(self):
        """Test toggle raises ValueError for non-existent task."""
        repo = TaskRepository()
        service = TaskService(repo)
        with pytest.raises(ValueError) as exc_info:
            service.toggle_task(999)
        assert "not found" in str(exc_info.value)

    def test_get_task_found(self):
        """Test get_task returns task when exists."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Test task")
        task = service.get_task(1)
        assert task is not None
        assert task.description == "Test task"

    def test_get_task_not_found(self):
        """Test get_task returns None when not found."""
        repo = TaskRepository()
        service = TaskService(repo)
        task = service.get_task(999)
        assert task is None

    def test_count_empty(self):
        """Test count returns 0 for empty list."""
        repo = TaskRepository()
        service = TaskService(repo)
        assert service.count() == 0

    def test_count_with_tasks(self):
        """Test count returns correct number."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Task 1")
        service.add_task("Task 2")
        assert service.count() == 2

    def test_update_preserves_is_complete(self):
        """Test update doesn't change is_complete status."""
        repo = TaskRepository()
        service = TaskService(repo)
        service.add_task("Task 1")
        service.toggle_task(1)  # Mark complete
        service.update_task(1, "Updated description")
        task = service.get_task(1)
        assert task.is_complete is True
        assert task.description == "Updated description"
