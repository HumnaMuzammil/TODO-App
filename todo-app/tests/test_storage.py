"""Tests for memory storage."""

import pytest
from uuid import uuid4

from app.models.task import TodoTask
from app.models.task_status import TaskStatus, TaskPriority
from app.storage.memory_storage import MemoryStorage


class TestMemoryStorage:
    """Tests for MemoryStorage class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.storage = MemoryStorage()

    def test_storage_create(self):
        """Test task creation in storage."""
        task = TodoTask(title="Test Task")
        created = self.storage.create(task)
        assert created.id == task.id
        assert task in self.storage._tasks.values()

    def test_storage_get_by_id(self):
        """Test retrieving task by ID."""
        task = TodoTask(title="Test Task")
        self.storage.create(task)
        retrieved = self.storage.get_by_id(task.id)
        assert retrieved is not None
        assert retrieved.id == task.id
        assert retrieved.title == "Test Task"

    def test_storage_get_not_found(self):
        """Test retrieving non-existent task returns None."""
        fake_id = uuid4()
        result = self.storage.get_by_id(fake_id)
        assert result is None

    def test_storage_get_all(self):
        """Test retrieving all tasks."""
        task1 = TodoTask(title="Task 1")
        task2 = TodoTask(title="Task 2")
        self.storage.create(task1)
        self.storage.create(task2)
        tasks = self.storage.get_all()
        assert len(tasks) == 2
        assert task1 in tasks
        assert task2 in tasks

    def test_storage_update(self):
        """Test updating a task."""
        task = TodoTask(title="Original Title")
        self.storage.create(task)
        original_updated = task.updated_at

        task.title = "New Title"
        updated = self.storage.update(task)
        assert updated.title == "New Title"
        assert updated.updated_at >= original_updated

    def test_storage_delete(self):
        """Test deleting a task."""
        task = TodoTask(title="To Delete")
        self.storage.create(task)
        assert self.storage.get_by_id(task.id) is not None

        result = self.storage.delete(task.id)
        assert result is True
        assert self.storage.get_by_id(task.id) is None

    def test_storage_delete_not_found(self):
        """Test deleting non-existent task returns False."""
        fake_id = uuid4()
        result = self.storage.delete(fake_id)
        assert result is False

    def test_storage_count(self):
        """Test counting tasks."""
        assert self.storage.count() == 0
        self.storage.create(TodoTask(title="Task 1"))
        assert self.storage.count() == 1
        self.storage.create(TodoTask(title="Task 2"))
        assert self.storage.count() == 2

    def test_storage_clear(self):
        """Test clearing all tasks."""
        self.storage.create(TodoTask(title="Task 1"))
        self.storage.create(TodoTask(title="Task 2"))
        assert self.storage.count() == 2

        self.storage.clear()
        assert self.storage.count() == 0

    def test_storage_preserves_task_identity(self):
        """Test that storage maintains task identity."""
        task = TodoTask(title="Identity Test")
        self.storage.create(task)

        retrieved = self.storage.get_by_id(task.id)
        assert retrieved is task
