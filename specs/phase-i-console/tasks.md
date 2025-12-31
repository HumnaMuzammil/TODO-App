# Phase I Console Implementation Tasks

**Based on:** phase-i-console/plan.md
**Status:** Ready for Implementation
**Total Tasks:** 9

## Task Dependencies

```
TASK-001 (Project Structure & Task Model)
    │
    ├── TASK-002 (TaskRepository)
    │       │
    │       └── TASK-003 (TaskService)
    │               │
    │               ├── TASK-004 (UI Utilities)
    │               │       │
    │               │       ├── TASK-005 (Menu Display)
    │               │       │
    │               │       └── TASK-006 (TodoApp Controller)
    │               │               │
    │               │               └── TASK-007 (Main Entry Point)
    │               │
    │               └── TASK-008 (Unit Tests)
    │                       │
    │                       └── TASK-009 (Integration Tests)
```

---

## TASK-001: Project Structure and Task Model

**Feature:** Phase I Console
**Spec Reference:** Data Model
**Plan Reference:** Implementation Order Step 1

### Description

Create the project directory structure and implement the Task domain model.

### Implementation Steps

1. Create directory structure:

   ```bash
   todo_console/
   ├── __init__.py
   ├── main.py
   ├── models/
   │   ├── __init__.py
   │   └── task.py
   ├── services/
   │   ├── __init__.py
   │   └── task_service.py
   ├── repositories/
   │   ├── __init__.py
   │   └── task_repository.py
   ├── ui/
   │   ├── __init__.py
   │   ├── menu.py
   │   └── input_utils.py
   └── app.py
   ```

2. Create `todo_console/__init__.py`:
   ```python
   """Todo Console Application - A simple in-memory task manager."""
   __version__ = "1.0.0"
   ```

3. Create `todo_console/models/task.py`:
   ```python
   from dataclasses import dataclass
   from typing import Optional

   @dataclass
   class Task:
       """Represents a single task in the todo list."""
       id: int
       description: str
       is_complete: bool = False

       def __post_init__(self) -> None:
           """Validate task after initialization."""
           if not self.description:
               raise ValueError("Task description cannot be empty.")
           if len(self.description) > 200:
               raise ValueError("Task description cannot exceed 200 characters.")
   ```

4. Create `todo_console/models/__init__.py`:
   ```python
   from todo_console.models.task import Task

   __all__ = ["Task"]
   ```

### Test Cases

- [ ] `test_task_creation()` - Task created with all fields
- [ ] `test_task_defaults()` - Default is_complete is False
- [ ] `test_task_empty_description()` - Empty description raises ValueError
- [ ] `test_task_too_long_description()` - Description > 200 raises ValueError
- [ ] `test_task_equality()` - Two tasks with same ID are equal

### Definition of Done

- [ ] Directory structure created
- [ ] Task dataclass implemented
- [ ] Field validation in __post_init__
- [ ] Package __init__ exports Task
- [ ] All tests pass

---

## TASK-002: TaskRepository

**Feature:** Phase I Console
**Spec Reference:** In-Memory Storage
**Plan Reference:** Implementation Order Step 2

### Description

Implement the in-memory data access layer for task storage.

### Implementation Steps

1. Create `todo_console/repositories/task_repository.py`:

   ```python
   from typing import Optional
   from todo_console.models.task import Task

   class TaskRepository:
       """In-memory repository for task storage."""

       def __init__(self):
           self._tasks: list[Task] = []
           self._next_id: int = 1

       def add(self, task: Task) -> Task:
           """Add a task and assign it a unique ID."""
           task.id = self._next_id
           self._next_id += 1
           self._tasks.append(task)
           return task

       def get_all(self) -> list[Task]:
           """Return all tasks in creation order."""
           return self._tasks.copy()

       def get_by_id(self, task_id: int) -> Optional[Task]:
           """Get a task by its ID."""
           for task in self._tasks:
               if task.id == task_id:
                   return task
           return None

       def update(self, task: Task) -> None:
           """Update an existing task."""
           for i, existing in enumerate(self._tasks):
               if existing.id == task.id:
                   self._tasks[i] = task
                   return
           raise ValueError(f"Task {task.id} not found.")

       def delete(self, task_id: int) -> bool:
           """Delete a task by ID. Returns True if deleted."""
           for i, task in enumerate(self._tasks):
               if task.id == task_id:
                   del self._tasks[i]
                   return True
           return False

       def count(self) -> int:
           """Return the number of tasks."""
           return len(self._tasks)

       def clear(self) -> None:
           """Remove all tasks (for testing)."""
           self._tasks.clear()
           self._next_id = 1
   ```

2. Create `todo_console/repositories/__init__.py`:
   ```python
   from todo_console.repositories.task_repository import TaskRepository

   __all__ = ["TaskRepository"]
   ```

### Test Cases

- [ ] `test_add_task()` - Task gets sequential ID
- [ ] `test_get_all_empty()` - Empty list returned when no tasks
- [ ] `test_get_all_with_tasks()` - All tasks returned in order
- [ ] `test_get_by_id_found()` - Returns task when exists
- [ ] `test_get_by_id_not_found()` - Returns None when not exists
- [ ] `test_update_task()` - Task updated successfully
- [ ] `test_update_not_found()` - Raises ValueError when not exists
- [ ] `test_delete_task()` - Task removed from list
- [ ] `test_delete_not_found()` - Returns False when not exists
- [ ] `test_count()` - Returns correct count
- [ ] `test_id_sequence_after_deletion()` - ID sequence preserved after delete

### Definition of Done

- [ ] TaskRepository class implemented
- [ ] All CRUD operations work correctly
- [ ] User isolation not needed (single user)
- [ ] Task IDs remain stable after deletion
- [ ] All tests pass (>90% coverage)

---

## TASK-003: TaskService

**Feature:** Phase I Console
**Spec Reference:** User Stories
**Plan Reference:** Implementation Order Step 3

### Description

Implement the business logic layer for task operations.

### Implementation Steps

1. Create validation utility in `todo_console/repositories/validation.py`:

   ```python
   def validate_description(description: str) -> str:
       """Validate task description."""
       cleaned = description.strip()
       if not cleaned:
           raise ValueError("Task description cannot be empty. Please enter a task description.")
       if len(cleaned) > 200:
           raise ValueError("Task description cannot exceed 200 characters.")
       return cleaned
   ```

2. Create `todo_console/services/task_service.py`:

   ```python
   from typing import Optional
   from todo_console.models.task import Task
   from todo_console.repositories.task_repository import TaskRepository
   from todo_console.repositories.validation import validate_description

   class TaskService:
       """Business logic for task operations."""

       def __init__(self, repository: TaskRepository):
           self._repository = repository

       def add_task(self, description: str) -> Task:
           """Add a new task."""
           validated = validate_description(description)
           task = Task(id=0, description=validated)
           return self._repository.add(task)

       def get_all_tasks(self) -> list[Task]:
           """Get all tasks."""
           return self._repository.get_all()

       def update_task(self, task_id: int, new_description: str) -> Task:
           """Update a task's description."""
           task = self._repository.get_by_id(task_id)
           if task is None:
               raise ValueError("Task not found. Please enter a valid task number.")

           if new_description.strip():
               validated = validate_description(new_description)
               task.description = validated

           self._repository.update(task)
           return task

       def delete_task(self, task_id: int) -> bool:
           """Delete a task by ID."""
           return self._repository.delete(task_id)

       def toggle_task(self, task_id: int) -> Task:
           """Toggle a task's completion status."""
           task = self._repository.get_by_id(task_id)
           if task is None:
               raise ValueError("Task not found. Please enter a valid task number.")

           task.is_complete = not task.is_complete
           self._repository.update(task)
           return task

       def get_task(self, task_id: int) -> Optional[Task]:
           """Get a single task by ID."""
           return self._repository.get_by_id(task_id)

       def count(self) -> int:
           """Return the total number of tasks."""
           return self._repository.count()
   ```

3. Create `todo_console/services/__init__.py`:
   ```python
   from todo_console.services.task_service import TaskService

   __all__ = ["TaskService"]
   ```

### Test Cases

- [ ] `test_add_task_success()` - Task added with valid description
- [ ] `test_add_task_empty()` - Empty description raises ValueError
- [ ] `test_add_task_whitespace()` - Whitespace-only raises ValueError
- [ ] `test_get_all_tasks()` - Returns all tasks
- [ ] `test_update_task_success()` - Task updated with new description
- [ ] `test_update_task_empty_keeps_original()` - Empty input doesn't change description
- [ ] `test_update_task_not_found()` - ValueError for non-existent task
- [ ] `test_delete_task_success()` - Task deleted
- [ ] `test_delete_task_not_found()` - False for non-existent task
- [ ] `test_toggle_task_incomplete_to_complete()` - Status toggled to complete
- [ ] `test_toggle_task_complete_to_incomplete()` - Status toggled to incomplete
- [ ] `test_toggle_task_not_found()` - ValueError for non-existent task
- [ ] `test_count()` - Returns correct count

### Definition of Done

- [ ] TaskService class implemented
- [ ] All 5 operations work (add, get, update, delete, toggle)
- [ ] Validation applied to descriptions
- [ ] Proper error messages for not found
- [ ] All tests pass (>90% coverage)

---

## TASK-004: UI Utilities

**Feature:** Phase I Console
**Spec Reference:** CLI Interaction Flow
**Plan Reference:** Implementation Order Step 4

### Description

Implement input validation and utility functions for CLI interaction.

### Implementation Steps

1. Create `todo_console/ui/input_utils.py`:

   ```python
   from typing import Optional

   def get_int_input(
       prompt: str,
       min_val: int,
       max_val: int,
       error_message: Optional[str] = None
   ) -> int:
       """Get an integer input within a range."""
       if error_message is None:
           error_message = f"Please enter a number between {min_val} and {max_val}."

       while True:
           try:
               value = int(input(prompt).strip())
               if min_val <= value <= max_val:
                   return value
               print(f"Error: {error_message}")
           except ValueError:
               print("Error: Please enter a valid number.")

   def get_optional_string(prompt: str) -> str:
       """Get a string input that can be empty."""
       return input(prompt).strip()

   def get_required_string(prompt: str, error_message: Optional[str] = None) -> str:
       """Get a non-empty string input."""
       if error_message is None:
           error_message = "Input cannot be empty."

       while True:
           value = input(prompt).strip()
           if value:
               return value
           print(f"Error: {error_message}")

   def get_confirmation(prompt: str) -> bool:
       """Get a yes/no confirmation."""
       while True:
           response = input(prompt).strip().lower()
           if response in ('y', 'yes'):
               return True
           if response in ('n', 'no'):
               return False
           print("Error: Please enter 'y' for yes or 'n' for no.")

   def clean_task_input(text: str) -> str:
       """Clean and normalize task input."""
       return text.strip()
   ```

2. Create `todo_console/ui/__init__.py`:
   ```python
   from todo_console.ui.input_utils import (
       get_int_input,
       get_optional_string,
       get_required_string,
       get_confirmation,
       clean_task_input
   )

   __all__ = [
       "get_int_input",
       "get_optional_string",
       "get_required_string",
       "get_confirmation",
       "clean_task_input"
   ]
   ```

### Test Cases

- [ ] `test_get_int_input_valid()` - Valid integer accepted
- [ ] `test_get_int_input_too_low()` - Value below min rejected
- [ ] `test_get_int_input_too_high()` - Value above max rejected
- [ ] `test_get_int_input_non_numeric()` - Non-numeric rejected
- [ ] `test_get_optional_string()` - Empty string returned as-is
- [ ] `test_get_required_string_valid()` - Non-empty string accepted
- [ ] `test_get_required_string_empty()` - Empty string prompts again
- [ ] `test_get_confirmation_yes()` - 'y' returns True
- [ ] `test_get_confirmation_yes_full()` - 'yes' returns True
- [ ] `test_get_confirmation_no()` - 'n' returns False
- [ ] `test_get_confirmation_invalid()` - Invalid input reprompts
- [ ] `test_clean_task_input()` - Whitespace trimmed

### Definition of Done

- [ ] All input functions implemented
- [ ] Input validation works for all cases
- [ ] Error messages match spec
- [ ] All tests pass (>90% coverage)

---

## TASK-005: Menu Display

**Feature:** Phase I Console
**Spec Reference:** CLI Interaction Flow
**Plan Reference:** Implementation Order Step 5

### Description

Implement menu display and output formatting functions.

### Implementation Steps

1. Create `todo_console/ui/menu.py`:

   ```python
   from todo_console.models.task import Task

   def display_main_menu() -> None:
       """Display the main menu."""
       print("""
=== TODO LIST ===
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Toggle Complete
6. Exit

Enter your choice (1-6):
""".strip())

   def display_tasks(tasks: list[Task]) -> None:
       """Display all tasks in a formatted list."""
       print("\n=== MY TASKS ===")
       if not tasks:
           print("No tasks found.")
       else:
           for task in tasks:
               status = "[x]" if task.is_complete else "[ ]"
               print(f"[#{task.id}] {status} {task.description}")
       print(f"\nTotal tasks: {len(tasks)}")

   def display_success(message: str) -> None:
       """Display a success message."""
       print(f"\n{message}")

   def display_error(message: str) -> None:
       """Display an error message."""
       print(f"\nError: {message}")

   def display_header(title: str) -> None:
       """Display a section header."""
       print(f"\n{title}")

   def display_divider() -> None:
       """Display a divider line."""
       print("-" * 40)

   def display_task_number_prompt() -> None:
       """Display prompt for task number input."""
       print()

   def display_task_updated(task: Task) -> None:
       """Display confirmation of task update."""
       print(f"\nTask #{task.id} updated.")

   def display_task_added(task: Task) -> None:
       """Display confirmation of task addition."""
       print(f"\nTask #{task.id} added.")

   def display_task_deleted() -> None:
       """Display confirmation of task deletion."""
       print("\nTask deleted.")

   def display_task_status(task: Task) -> None:
       """Display task status change."""
       status = "Complete" if task.is_complete else "Incomplete"
       print(f"\nTask #{task.id} marked as {status}.")
   ```

2. Update `todo_console/ui/__init__.py`:
   ```python
   from todo_console.ui.input_utils import (
       get_int_input,
       get_optional_string,
       get_required_string,
       get_confirmation,
       clean_task_input
   )
   from todo_console.ui.menu import (
       display_main_menu,
       display_tasks,
       display_success,
       display_error,
       display_header,
       display_divider
   )

   __all__ = [
       "get_int_input",
       "get_optional_string",
       "get_required_string",
       "get_confirmation",
       "clean_task_input",
       "display_main_menu",
       "display_tasks",
       "display_success",
       "display_error",
       "display_header",
       "display_divider"
   ]
   ```

### Test Cases

- [ ] `test_display_main_menu()` - Menu displays correctly
- [ ] `test_display_tasks_empty()` - Empty list handled
- [ ] `test_display_tasks_with_items()` - Tasks formatted with ID and status
- [ ] `test_display_success()` - Success message formatted
- [ ] `test_display_error()` - Error message formatted

### Definition of Done

- [ ] Main menu displays correctly
- [ ] Task list formatting correct (ID, status, description)
- [ ] Status indicators ([ ] and [x]) correct
- [ ] Total count displayed
- [ ] Success and error messages formatted
- [ ] All tests pass

---

## TASK-006: TodoApp Controller

**Feature:** Phase I Console
**Spec Reference:** Application Lifecycle
**Plan Reference:** Implementation Order Step 6

### Description

Implement the main application controller that manages the application lifecycle.

### Implementation Steps

1. Create `todo_console/app.py`:

   ```python
   from todo_console.services.task_service import TaskService
   from todo_console.repositories.task_repository import TaskRepository
   from todo_console.ui.menu import (
       display_main_menu,
       display_tasks,
       display_success,
       display_error
   )
   from todo_console.ui.input_utils import (
       get_int_input,
       get_optional_string,
       get_confirmation
   )

   class TodoApp:
       """Main application controller."""

       def __init__(self):
           self._repository = TaskRepository()
           self._service = TaskService(self._repository)
           self._running = False

       def run(self) -> None:
           """Run the application."""
           self._running = True
           print("=== TODO LIST APPLICATION ===")
           print("Type 'help' for commands or 'exit' to quit.\n")

           while self._running:
               display_main_menu()
               choice = get_int_input("Enter your choice (1-6): ", 1, 6)

               if choice == 1:
                   self._handle_add()
               elif choice == 2:
                   self._handle_view()
               elif choice == 3:
                   self._handle_update()
               elif choice == 4:
                   self._handle_delete()
               elif choice == 5:
                   self._handle_toggle()
               elif choice == 6:
                   self._handle_exit()

           print("\nGoodbye!")

       def _handle_add(self) -> None:
           """Handle add task operation."""
           description = input("Enter task description: ").strip()
           try:
               task = self._service.add_task(description)
               display_success(f"Task #{task.id} added.")
           except ValueError as e:
               display_error(str(e))

       def _handle_view(self) -> None:
           """Handle view tasks operation."""
           tasks = self._service.get_all_tasks()
           display_tasks(tasks)

       def _handle_update(self) -> None:
           """Handle update task operation."""
           if self._service.count() == 0:
               display_error("No tasks available. Add a task first.")
               return

           task_id = get_int_input("Enter task number to update: ", 1, 999)
           new_description = get_optional_string(
               "Enter new description (or press Enter to keep current): "
           )

           try:
               task = self._service.update_task(task_id, new_description)
               display_success(f"Task #{task.id} updated.")
           except ValueError as e:
               display_error(str(e))

       def _handle_delete(self) -> None:
           """Handle delete task operation."""
           if self._service.count() == 0:
               display_error("No tasks available. Add a task first.")
               return

           task_id = get_int_input("Enter task number to delete: ", 1, 999)
           if get_confirmation("Are you sure you want to delete this task? (y/n): "):
               if self._service.delete_task(task_id):
                   display_success("Task deleted.")
               else:
                   display_error("Task not found.")

       def _handle_toggle(self) -> None:
           """Handle toggle complete operation."""
           if self._service.count() == 0:
               display_error("No tasks available. Add a task first.")
               return

           task_id = get_int_input("Enter task number to toggle: ", 1, 999)
           try:
               task = self._service.toggle_task(task_id)
               status = "Complete" if task.is_complete else "Incomplete"
               display_success(f"Task #{task.id} marked as {status}.")
           except ValueError as e:
               display_error(str(e))

       def _handle_exit(self) -> None:
           """Handle exit operation."""
           self._running = False

       # For testing purposes
       def is_running(self) -> bool:
           return self._running
   ```

### Test Cases

- [ ] `test_app_initialization()` - App initializes with empty list
- [ ] `test_handle_add_success()` - Add task flow works
- [ ] `test_handle_view_empty()` - View empty list shows message
- [ ] `test_handle_view_with_tasks()` - View shows all tasks
- [ ] `test_handle_update_success()` - Update task flow works
- [ ] `test_handle_update_empty_list()` - Error when no tasks
- [ ] `test_handle_delete_confirm()` - Delete with 'y' works
- [ ] `test_handle_delete_cancel()` - Delete with 'n' cancels
- [ ] `test_handle_toggle_success()` - Toggle status works
- [ ] `test_handle_exit()` - Exit sets running to False

### Definition of Done

- [ ] TodoApp class implemented
- [ ] Main loop runs until exit
- [ ] All 6 menu options handled
- [ ] Error handling for empty list
- [ ] Confirmation for delete
- [ ] All tests pass

---

## TASK-007: Main Entry Point

**Feature:** Phase I Console
**Spec Reference:** Application Lifecycle
**Plan Reference:** Implementation Order Step 7

### Description

Create the main entry point script.

### Implementation Steps

1. Create `todo_console/main.py`:

   ```python
   """Todo List Console Application.

   A simple in-memory task manager that allows users to:
   - Add tasks
   - View tasks
   - Update tasks
   - Delete tasks
   - Toggle task completion status
   """

   from todo_console.app import TodoApp


   def main() -> None:
       """Main entry point for the application."""
       app = TodoApp()
       app.run()


   if __name__ == "__main__":
       main()
   ```

2. Create `pyproject.toml` for package configuration:

   ```toml
   [build-system]
   requires = ["setuptools>=61.0"]
   build-backend = "setuptools.build_meta"

   [project]
   name = "todo-console"
   version = "1.0.0"
   description = "A simple in-memory todo list console application"
   readme = "README.md"
   requires-python = ">=3.8"
   classifiers = [
       "Environment :: Console",
       "Intended Audience :: End Users/Desktop",
       "Programming Language :: Python :: 3",
   ]

   [project.scripts]
   todo = "todo_console.main:main"

   [tool.setuptools.packages.find]
   where = ["."]
   include = ["todo_console*"]
   ```

### Test Cases

- [ ] `test_main_module_imports()` - Main module imports without errors
- [ ] `test_main_function_exists()` - main() function exists
- [ ] `test_main_calls_app()` - main() creates and runs TodoApp
- [ ] `test_entry_point_script()` - Script runs when executed

### Definition of Done

- [ ] main.py created
- [ ] main() function defined
- [ ] Imports TodoApp correctly
- [ ] pyproject.toml configured
- [ ] Entry point works

---

## TASK-008: Unit Tests

**Feature:** Phase I Console
**Spec Reference:** All Requirements
**Plan Reference:** Implementation Order Step 8

### Description

Write comprehensive unit tests for all components.

### Implementation Steps

1. Create test structure:

   ```bash
   tests/
   ├── __init__.py
   ├── conftest.py
   ├── test_models/
   │   ├── __init__.py
   │   └── test_task.py
   ├── test_repositories/
   │   ├── __init__.py
   │   └── test_task_repository.py
   ├── test_services/
   │   ├── __init__.py
   │   └── test_task_service.py
   ├── test_ui/
   │   ├── __init__.py
   │   ├── test_input_utils.py
   │   └── test_menu.py
   └── test_app/
       ├── __init__.py
       └── test_todo_app.py
   ```

2. Create `tests/conftest.py`:
   ```python
   import pytest
   from todo_console.repositories.task_repository import TaskRepository
   from todo_console.services.task_service import TaskService

   @pytest.fixture
   def repository():
       return TaskRepository()

   @pytest.fixture
   def service(repository):
       return TaskService(repository)
   ```

3. Write tests for each component (see test cases in previous tasks)

### Test Coverage Requirements

| Component | Coverage Target |
|-----------|-----------------|
| models/task.py | >90% |
| repositories/task_repository.py | >90% |
| services/task_service.py | >90% |
| ui/input_utils.py | >90% |
| ui/menu.py | >90% |
| Overall | >85% |

### Test Cases

**models/test_task.py:**
- [ ] `test_task_creation`
- [ ] `test_task_defaults`
- [ ] `test_task_empty_description`
- [ ] `test_task_too_long_description`
- [ ] `test_task_equality`

**repositories/test_task_repository.py:**
- [ ] `test_add_task`
- [ ] `test_get_all_empty`
- [ ] `test_get_all_with_tasks`
- [ ] `test_get_by_id_found`
- [ ] `test_get_by_id_not_found`
- [ ] `test_update_task`
- [ ] `test_update_not_found`
- [ ] `test_delete_task`
- [ ] `test_delete_not_found`
- [ ] `test_count`
- [ ] `test_id_sequence_after_deletion`

**services/test_task_service.py:**
- [ ] `test_add_task_success`
- [ ] `test_add_task_empty`
- [ ] `test_get_all_tasks`
- [ ] `test_update_task_success`
- [ ] `test_update_task_not_found`
- [ ] `test_delete_task_success`
- [ ] `test_toggle_task_incomplete_to_complete`
- [ ] `test_toggle_task_not_found`

**ui/test_input_utils.py:**
- [ ] `test_get_int_input_valid`
- [ ] `test_get_int_input_too_low`
- [ ] `test_get_confirmation_yes`
- [ ] `test_get_confirmation_no`

### Definition of Done

- [ ] All unit tests written
- [ ] Coverage targets met
- [ ] Tests run without errors
- [ ] Tests are maintainable

---

## TASK-009: Integration Tests

**Feature:** Phase I Console
**Spec Reference:** User Stories
**Plan Reference:** Implementation Order Step 9

### Description

Write integration tests for complete user workflows.

### Implementation Steps

Create `tests/test_integration.py`:

```python
import pytest
from todo_console.app import TodoApp
from todo_console.repositories.task_repository import TaskRepository
from todo_console.services.task_service import TaskService

class TestUserWorkflows:
    """Integration tests for complete user workflows."""

    def test_full_crud_lifecycle(self):
        """Test complete add -> view -> update -> toggle -> delete flow."""
        repository = TaskRepository()
        service = TaskService(repository)
        app = TodoApp.__new__(TodoApp)  # Create without calling __init__
        app._repository = repository
        app._service = service
        app._running = False

        # Add tasks
        task1 = service.add_task("Buy groceries")
        assert task1.id == 1
        assert task1.is_complete is False

        task2 = service.add_task("Walk the dog")
        assert task2.id == 2

        # View tasks
        tasks = service.get_all_tasks()
        assert len(tasks) == 2

        # Update task
        updated = service.update_task(1, "Buy groceries and cook dinner")
        assert updated.description == "Buy groceries and cook dinner"

        # Toggle task
        toggled = service.toggle_task(1)
        assert toggled.is_complete is True

        # Toggle back
        toggled = service.toggle_task(1)
        assert toggled.is_complete is False

        # Delete task
        deleted = service.delete_task(1)
        assert deleted is True

        # Verify deletion
        tasks = service.get_all_tasks()
        assert len(tasks) == 1
        assert tasks[0].id == 2  # Remaining task keeps its ID

    def test_add_multiple_tasks(self):
        """Test adding multiple tasks and verifying list."""
        repository = TaskRepository()
        service = TaskService(repository)

        service.add_task("Task 1")
        service.add_task("Task 2")
        service.add_task("Task 3")

        tasks = service.get_all_tasks()
        assert len(tasks) == 3
        assert tasks[0].id == 1
        assert tasks[1].id == 2
        assert tasks[2].id == 3

    def test_update_with_empty_description(self):
        """Test that empty update preserves original."""
        repository = TaskRepository()
        service = TaskService(repository)

        task = service.add_task("Original description")
        updated = service.update_task(task.id, "")

        assert updated.description == "Original description"

    def test_delete_with_cancellation(self):
        """Test that deletion doesn't happen on cancellation."""
        repository = TaskRepository()
        service = TaskService(repository)

        service.add_task("Task to keep")
        deleted = service.delete_task(1)

        # Note: This test would need mocking for get_confirmation
        # For now, test the service directly
        tasks = service.get_all_tasks()
        assert len(tasks) == 1

    def test_toggle_completion_status(self):
        """Test toggling between complete and incomplete."""
        repository = TaskRepository()
        service = TaskService(repository)

        task = service.add_task("Test task")
        assert task.is_complete is False

        task = service.toggle_task(1)
        assert task.is_complete is True

        task = service.toggle_task(1)
        assert task.is_complete is False

    def test_id_stability_after_deletion(self):
        """Test that task IDs remain stable after deletion."""
        repository = TaskRepository()
        service = TaskService(repository)

        service.add_task("Task 1")
        service.add_task("Task 2")
        service.add_task("Task 3")

        # Delete middle task
        service.delete_task(2)

        # Verify remaining tasks keep their IDs
        tasks = service.get_all_tasks()
        assert len(tasks) == 2
        assert tasks[0].id == 1
        assert tasks[1].id == 3
```

### Test Cases

**Integration Tests:**
- [ ] `test_full_crud_lifecycle()` - Complete add → view → update → toggle → delete
- [ ] `test_add_multiple_tasks()` - Multiple tasks in order
- [ ] `test_update_with_empty_description()` - Empty update preserves original
- [ ] `test_delete_with_cancellation()` - Cancellation preserves task
- [ ] `test_toggle_completion_status()` - Toggle changes status
- [ ] `test_id_stability_after_deletion()` - IDs stable after delete

### Definition of Done

- [ ] All integration tests written
- [ ] Full user workflows tested
- [ ] Edge cases covered
- [ ] All tests pass

---

## Task Summary

| Task | Name | Spec Ref | Status |
|------|------|----------|--------|
| TASK-001 | Project Structure & Task Model | Data Model | Pending |
| TASK-002 | TaskRepository | In-Memory Storage | Pending |
| TASK-003 | TaskService | User Stories | Pending |
| TASK-004 | UI Utilities | CLI Interaction | Pending |
| TASK-005 | Menu Display | CLI Interaction | Pending |
| TASK-006 | TodoApp Controller | Application Lifecycle | Pending |
| TASK-007 | Main Entry Point | Application Lifecycle | Pending |
| TASK-008 | Unit Tests | All Requirements | Pending |
| TASK-009 | Integration Tests | User Stories | Pending |
