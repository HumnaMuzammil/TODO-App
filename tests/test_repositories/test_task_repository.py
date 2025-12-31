import pytest
from todo_console.models.task import Task
from todo_console.repositories.task_repository import TaskRepository


class TestTaskRepository:
    """Tests for TaskRepository."""

    def test_add_task(self):
        """Test adding a task assigns sequential ID."""
        repo = TaskRepository()
        task = Task(id=0, description="Buy groceries")
        result = repo.add(task)
        assert result.id == 1
        assert len(repo.get_all()) == 1

    def test_add_multiple_tasks_ids(self):
        """Test multiple tasks get sequential IDs."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task 1"))
        repo.add(Task(id=0, description="Task 2"))
        repo.add(Task(id=0, description="Task 3"))
        tasks = repo.get_all()
        assert tasks[0].id == 1
        assert tasks[1].id == 2
        assert tasks[2].id == 3

    def test_get_all_empty(self):
        """Test get_all returns empty list when no tasks."""
        repo = TaskRepository()
        assert repo.get_all() == []

    def test_get_all_with_tasks(self):
        """Test get_all returns all tasks in order."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task 1"))
        repo.add(Task(id=0, description="Task 2"))
        tasks = repo.get_all()
        assert len(tasks) == 2
        assert tasks[0].description == "Task 1"
        assert tasks[1].description == "Task 2"

    def test_get_by_id_found(self):
        """Test get_by_id returns task when exists."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Buy groceries"))
        task = repo.get_by_id(1)
        assert task is not None
        assert task.description == "Buy groceries"

    def test_get_by_id_not_found(self):
        """Test get_by_id returns None when not found."""
        repo = TaskRepository()
        task = repo.get_by_id(999)
        assert task is None

    def test_update_task(self):
        """Test updating a task."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Buy groceris"))
        task = repo.get_by_id(1)
        task.description = "Buy groceries"
        repo.update(task)
        updated = repo.get_by_id(1)
        assert updated.description == "Buy groceries"

    def test_update_not_found(self):
        """Test update raises ValueError for non-existent task."""
        repo = TaskRepository()
        task = Task(id=999, description="Does not exist")
        with pytest.raises(ValueError) as exc_info:
            repo.update(task)
        assert "not found" in str(exc_info.value)

    def test_delete_task(self):
        """Test deleting a task."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task to delete"))
        assert repo.count() == 1
        result = repo.delete(1)
        assert result is True
        assert repo.count() == 0
        assert repo.get_by_id(1) is None

    def test_delete_not_found(self):
        """Test delete returns False for non-existent task."""
        repo = TaskRepository()
        result = repo.delete(999)
        assert result is False

    def test_count_empty(self):
        """Test count returns 0 when no tasks."""
        repo = TaskRepository()
        assert repo.count() == 0

    def test_count_with_tasks(self):
        """Test count returns correct number."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task 1"))
        repo.add(Task(id=0, description="Task 2"))
        repo.add(Task(id=0, description="Task 3"))
        assert repo.count() == 3

    def test_id_sequence_after_deletion(self):
        """Test ID sequence is preserved after deletion."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task 1"))
        repo.add(Task(id=0, description="Task 2"))
        repo.add(Task(id=0, description="Task 3"))
        repo.delete(2)
        # Add new task - should get ID 4 (next in sequence)
        new_task = repo.add(Task(id=0, description="Task 4"))
        assert new_task.id == 4
        # Check remaining tasks keep their IDs
        tasks = repo.get_all()
        assert len(tasks) == 3
        assert tasks[0].id == 1
        assert tasks[1].id == 3
        assert tasks[2].id == 4

    def test_get_all_returns_copy(self):
        """Test get_all returns a copy of the list."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task 1"))
        tasks1 = repo.get_all()
        tasks1.append("modified")
        tasks2 = repo.get_all()
        assert len(tasks2) == 1  # Original unchanged

    def test_clear(self):
        """Test clearing all tasks."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task 1"))
        repo.add(Task(id=0, description="Task 2"))
        repo.clear()
        assert repo.count() == 0
        # Next task should get ID 1 again
        new_task = repo.add(Task(id=0, description="New task"))
        assert new_task.id == 1

    def test_delete_middle_task(self):
        """Test deleting middle task keeps others intact."""
        repo = TaskRepository()
        repo.add(Task(id=0, description="Task 1"))
        repo.add(Task(id=0, description="Task 2"))
        repo.add(Task(id=0, description="Task 3"))
        repo.delete(2)
        tasks = repo.get_all()
        assert len(tasks) == 2
        assert tasks[0].id == 1
        assert tasks[1].id == 3
