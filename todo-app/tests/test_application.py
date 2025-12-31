"""Tests for application functionality."""

import pytest
from io import StringIO
from unittest.mock import patch, MagicMock
from datetime import datetime
from uuid import uuid4

from app.models.task import TodoTask
from app.models.task_status import TaskStatus, TaskPriority
from app.storage.memory_storage import MemoryStorage
from app.application import TodoApplication
from app.ui.menu import MenuOption, display_main_menu


class TestMenu:
    """Tests for menu functionality."""

    def test_menu_option_enum(self):
        """Test that menu option values are correct."""
        assert MenuOption.ADD_TASK.value == "1"
        assert MenuOption.VIEW_TASKS.value == "2"
        assert MenuOption.UPDATE_TASK.value == "3"
        assert MenuOption.DELETE_TASK.value == "4"
        assert MenuOption.MARK_COMPLETE.value == "5"
        assert MenuOption.MARK_INCOMPLETE.value == "6"
        assert MenuOption.EXIT.value == "7"

    def test_display_main_menu(self, capsys):
        """Test that main menu displays correctly."""
        display_main_menu()
        captured = capsys.readouterr()
        assert "Add Task" in captured.out
        assert "View Tasks" in captured.out
        assert "Exit" in captured.out


class TestTodoApplication:
    """Tests for TodoApplication class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.storage = MemoryStorage()
        self.app = TodoApplication(storage=self.storage)

    def test_application_init(self):
        """Test application initialization."""
        assert self.app.storage is not None
        assert self.app.storage.count() == 0

    def test_application_with_custom_storage(self):
        """Test application with custom storage."""
        custom_storage = MemoryStorage()
        app = TodoApplication(storage=custom_storage)
        assert app.storage is custom_storage

    def test_add_task_creates_task(self):
        """Test that adding a task creates it in storage."""
        task = TodoTask(title="Test Task")
        self.storage.create(task)
        assert self.storage.count() == 1

        retrieved = self.storage.get_by_id(task.id)
        assert retrieved is not None
        assert retrieved.title == "Test Task"

    def test_view_tasks_empty(self, capsys):
        """Test viewing tasks when empty."""
        self.app._handle_view_tasks()
        captured = capsys.readouterr()
        assert "No tasks found" in captured.out

    def test_view_tasks_with_data(self, capsys):
        """Test viewing tasks with data."""
        task1 = TodoTask(title="Task 1")
        task2 = TodoTask(title="Task 2")
        self.storage.create(task1)
        self.storage.create(task2)

        self.app._handle_view_tasks()
        captured = capsys.readouterr()
        assert "Task 1" in captured.out
        assert "Task 2" in captured.out

    def test_delete_task(self):
        """Test deleting a task."""
        task = TodoTask(title="To Delete")
        self.storage.create(task)
        assert self.storage.count() == 1

        self.storage.delete(task.id)
        assert self.storage.count() == 0

    def test_mark_complete(self):
        """Test marking a task as complete."""
        task = TodoTask(title="Test Task", status=TaskStatus.PENDING)
        self.storage.create(task)

        task.status = TaskStatus.COMPLETED
        self.storage.update(task)

        retrieved = self.storage.get_by_id(task.id)
        assert retrieved.status == TaskStatus.COMPLETED

    def test_mark_incomplete(self):
        """Test marking a task as incomplete."""
        task = TodoTask(title="Test Task", status=TaskStatus.COMPLETED)
        self.storage.create(task)

        task.status = TaskStatus.PENDING
        self.storage.update(task)

        retrieved = self.storage.get_by_id(task.id)
        assert retrieved.status == TaskStatus.PENDING

    def test_update_task(self):
        """Test updating a task."""
        task = TodoTask(title="Original")
        self.storage.create(task)

        task.title = "Updated"
        task.description = "New description"
        self.storage.update(task)

        retrieved = self.storage.get_by_id(task.id)
        assert retrieved.title == "Updated"
        assert retrieved.description == "New description"


class TestInputValidation:
    """Tests for input validation helpers."""

    def setup_method(self):
        """Set up test fixtures."""
        self.storage = MemoryStorage()
        self.app = TodoApplication(storage=self.storage)

    def test_get_task_id_valid(self, monkeypatch):
        """Test getting a valid task ID."""
        valid_id = str(uuid4())
        monkeypatch.setattr('builtins.input', lambda _: valid_id)
        result = self.app._get_task_id_from_input()
        assert str(result) == valid_id

    def test_get_task_id_cancel(self, monkeypatch):
        """Test cancelling task ID input."""
        monkeypatch.setattr('builtins.input', lambda _: 'c')
        result = self.app._get_task_id_from_input()
        assert result is None

    def test_get_task_id_invalid(self, monkeypatch, capsys):
        """Test invalid task ID input."""
        monkeypatch.setattr('builtins.input', lambda _: 'invalid-uuid')
        result = self.app._get_task_id_from_input()
        assert result is None
        captured = capsys.readouterr()
        assert "Invalid UUID" in captured.out

    def test_get_yes_no_yes(self, monkeypatch):
        """Test yes input."""
        monkeypatch.setattr('builtins.input', lambda _: 'y')
        result = self.app._get_yes_no("Confirm?")
        assert result is True

    def test_get_yes_no_no(self, monkeypatch):
        """Test no input."""
        monkeypatch.setattr('builtins.input', lambda _: 'n')
        result = self.app._get_yes_no("Confirm?")
        assert result is False

    def test_get_yes_no_yes_variations(self, monkeypatch):
        """Test variations of yes input."""
        for yes_input in ['yes', 'YES', 'Y']:
            monkeypatch.setattr('builtins.input', lambda v, i=yes_input: i)
            result = self.app._get_yes_no("Confirm?")
            assert result is True

    def test_get_yes_no_invalid(self, monkeypatch, capsys):
        """Test invalid yes/no input."""
        inputs = iter(['invalid', 'maybe', 'n'])
        monkeypatch.setattr('builtins.input', lambda v: next(inputs))
        result = self.app._get_yes_no("Confirm?")
        assert result is False
        captured = capsys.readouterr()
        assert "'y' or 'n'" in captured.out

    def test_get_task_id_valid(self, monkeypatch):
        """Test getting a valid task ID."""
        valid_id = str(uuid4())
        monkeypatch.setattr('builtins.input', lambda v: valid_id)
        result = self.app._get_task_id_from_input()
        assert str(result) == valid_id

    def test_get_task_id_cancel(self, monkeypatch):
        """Test cancelling task ID input."""
        monkeypatch.setattr('builtins.input', lambda v: 'c')
        result = self.app._get_task_id_from_input()
        assert result is None

    def test_get_task_id_invalid(self, monkeypatch, capsys):
        """Test invalid task ID input."""
        monkeypatch.setattr('builtins.input', lambda v: 'invalid-uuid')
        result = self.app._get_task_id_from_input()
        assert result is None
        captured = capsys.readouterr()
        assert "Invalid UUID" in captured.out

    def test_get_yes_no_yes(self, monkeypatch):
        """Test yes input."""
        monkeypatch.setattr('builtins.input', lambda v: 'y')
        result = self.app._get_yes_no("Confirm?")
        assert result is True

    def test_get_yes_no_no(self, monkeypatch):
        """Test no input."""
        monkeypatch.setattr('builtins.input', lambda v: 'n')
        result = self.app._get_yes_no("Confirm?")
        assert result is False

    def test_get_yes_no_yes_variations(self, monkeypatch):
        """Test variations of yes input."""
        for yes_input in ['yes', 'YES', 'Y']:
            monkeypatch.setattr('builtins.input', lambda v, i=yes_input: i)
            result = self.app._get_yes_no("Confirm?")
            assert result is True

    def test_get_yes_no_invalid(self, monkeypatch, capsys):
        """Test invalid yes/no input."""
        inputs = iter(['invalid', 'maybe', 'n'])
        monkeypatch.setattr('builtins.input', lambda v: next(inputs))
        result = self.app._get_yes_no("Confirm?")
        assert result is False
        captured = capsys.readouterr()
        assert "'y' or 'n'" in captured.out
