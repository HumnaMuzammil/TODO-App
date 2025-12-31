import pytest
from todo_console.models.task import Task


class TestTask:
    """Tests for Task model."""

    def test_task_creation(self):
        """Test task creation with all fields."""
        task = Task(id=1, description="Buy groceries", is_complete=False)
        assert task.id == 1
        assert task.description == "Buy groceries"
        assert task.is_complete is False

    def test_task_defaults(self):
        """Test that default is_complete is False."""
        task = Task(id=1, description="Test task")
        assert task.is_complete is False

    def test_task_empty_description(self):
        """Test that empty description raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            Task(id=1, description="")
        assert "Task description cannot be empty" in str(exc_info.value)

    def test_task_whitespace_description(self):
        """Test that whitespace-only description raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            Task(id=1, description="   ")
        assert "Task description cannot be empty" in str(exc_info.value)

    def test_task_too_long_description(self):
        """Test that description > 200 chars raises ValueError."""
        long_desc = "x" * 201
        with pytest.raises(ValueError) as exc_info:
            Task(id=1, description=long_desc)
        assert "cannot exceed 200 characters" in str(exc_info.value)

    def test_task_max_length_description(self):
        """Test that 200 character description is valid."""
        desc = "x" * 200
        task = Task(id=1, description=desc)
        assert len(task.description) == 200

    def test_task_equality(self):
        """Test that two tasks with same ID are equal."""
        task1 = Task(id=1, description="Task 1")
        task2 = Task(id=1, description="Task 1")
        assert task1 == task2

    def test_task_inequality(self):
        """Test that tasks with different IDs are not equal."""
        task1 = Task(id=1, description="Task")
        task2 = Task(id=2, description="Task")
        assert task1 != task2

    def test_task_to_dict(self):
        """Test to_dict method."""
        task = Task(id=1, description="Buy groceries", is_complete=True)
        result = task.to_dict()
        assert result == {
            "id": 1,
            "description": "Buy groceries",
            "is_complete": True,
        }

    def test_task_status_complete(self):
        """Test task with is_complete=True."""
        task = Task(id=1, description="Done task", is_complete=True)
        assert task.is_complete is True
