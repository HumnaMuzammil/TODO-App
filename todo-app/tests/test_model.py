"""Tests for task models."""

from datetime import datetime, timezone
from uuid import UUID

import pytest

from app.models.task import TodoTask
from app.models.task_status import TaskPriority, TaskStatus


class TestTaskStatus:
    """Tests for TaskStatus enum."""

    def test_status_enum_values(self):
        """Test that status enum values are correct."""
        assert TaskStatus.PENDING.value == "PENDING"
        assert TaskStatus.IN_PROGRESS.value == "IN_PROGRESS"
        assert TaskStatus.COMPLETED.value == "COMPLETED"

    def test_status_is_string_enum(self):
        """Test that TaskStatus is a string enum."""
        status = TaskStatus.PENDING
        assert isinstance(status, str)
        assert status == "PENDING"


class TestTaskPriority:
    """Tests for TaskPriority enum."""

    def test_priority_enum_values(self):
        """Test that priority enum values are correct."""
        assert TaskPriority.LOW.value == "LOW"
        assert TaskPriority.MEDIUM.value == "MEDIUM"
        assert TaskPriority.HIGH.value == "HIGH"
        assert TaskPriority.URGENT.value == "URGENT"

    def test_priority_is_string_enum(self):
        """Test that TaskPriority is a string enum."""
        priority = TaskPriority.MEDIUM
        assert isinstance(priority, str)
        assert priority == "MEDIUM"


class TestTodoTask:
    """Tests for TodoTask model."""

    def test_task_model_fields(self):
        """Test that all fields are defined correctly."""
        task = TodoTask(title="Test Task")
        assert task.title == "Test Task"
        assert task.description is None
        assert task.status == TaskStatus.PENDING
        assert task.priority == TaskPriority.MEDIUM
        assert task.category is None
        assert task.due_date is None
        assert isinstance(task.id, UUID)
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)

    def test_task_default_values(self):
        """Test that default values are applied correctly."""
        task = TodoTask(title="Default Test")
        assert task.status == TaskStatus.PENDING
        assert task.priority == TaskPriority.MEDIUM

    def test_task_with_all_fields(self):
        """Test creating a task with all fields."""
        now = datetime.utcnow()
        task = TodoTask(
            title="Full Task",
            description="A complete task",
            status=TaskStatus.COMPLETED,
            priority=TaskPriority.HIGH,
            category="Work",
            due_date=now
        )
        assert task.title == "Full Task"
        assert task.description == "A complete task"
        assert task.status == TaskStatus.COMPLETED
        assert task.priority == TaskPriority.HIGH
        assert task.category == "Work"
        assert task.due_date == now

    def test_task_str_representation_pending(self):
        """Test string representation of pending task."""
        task = TodoTask(title="My Task")
        assert str(task) == "[ ] My Task"

    def test_task_str_representation_completed(self):
        """Test string representation of completed task."""
        task = TodoTask(title="My Task", status=TaskStatus.COMPLETED)
        assert str(task) == "[x] My Task"

    def test_task_id_is_unique(self):
        """Test that each task gets a unique ID."""
        task1 = TodoTask(title="Task 1")
        task2 = TodoTask(title="Task 2")
        assert task1.id != task2.id

    def test_task_timestamps(self):
        """Test that timestamps are set on creation."""
        before = datetime.now(timezone.utc)
        task = TodoTask(title="Timestamp Test")
        after = datetime.now(timezone.utc)
        assert before <= task.created_at <= after
        assert before <= task.updated_at <= after
