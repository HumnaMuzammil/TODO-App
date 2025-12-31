# Phase I Console Application - Implementation Tasks

**Feature:** Console Todo Application
**Based on:** todo-crud/spec.md (adapted for CLI)
**Status:** Ready for Implementation
**Total Tasks:** 9

## Task Dependencies

```
CONSOLE-001 (Task Data Model & Storage)
    │
    ├── CONSOLE-002 (CLI Menu & Application Loop)
    │       │
    │       ├── CONSOLE-003 (Add Task Functionality)
    │       │       │
    │       │       └── CONSOLE-004 (View Task List)
    │       │               │
    │       │               ├── CONSOLE-005 (Update Task)
    │       │               │       │
    │       │               │       └── CONSOLE-006 (Delete Task)
    │       │               │
    │       │               └── CONSOLE-007 (Mark Complete/Incomplete)
    │       │
    │       └── CONSOLE-008 (Input Validation & Error Handling)
    │
    └── CONSOLE-009 (Application Startup & Exit Flow)
```

---

## CONSOLE-001: Task Data Model & In-Memory Storage

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - Data Model
**Plan Reference:** todo-crud/plan.md - Implementation Order Step 1

### Description

Create the task data model with in-memory storage for the console application. This establishes the core data structures and storage mechanism.

### Preconditions

- None (first task)

### Expected Output

- Working in-memory task storage
- Task model with all required fields
- Status and priority enums
- Ability to create, read, update, and delete tasks in memory

### Implementation Steps

1. Create `app/models/task_status.py` with enums:

   ```python
   from enum import Enum

   class TaskStatus(str, Enum):
       PENDING = "PENDING"
       IN_PROGRESS = "IN_PROGRESS"
       COMPLETED = "COMPLETED"

   class TaskPriority(str, Enum):
       LOW = "LOW"
       MEDIUM = "MEDIUM"
       HIGH = "HIGH"
       URGENT = "URGENT"
   ```

2. Create `app/models/task.py` with TodoTask model:

   ```python
   from datetime import datetime
   from uuid import UUID, uuid4
   from typing import Optional
   from dataclasses import dataclass, field

   @dataclass
   class TodoTask:
       id: UUID = field(default_factory=uuid4)
       title: str
       description: Optional[str] = None
       status: TaskStatus = TaskStatus.PENDING
       priority: TaskPriority = TaskPriority.MEDIUM
       category: Optional[str] = None
       due_date: Optional[datetime] = None
       created_at: datetime = field(default_factory=datetime.utcnow)
       updated_at: datetime = field(default_factory=datetime.utcnow)
   ```

3. Create `app/storage/memory_storage.py` with in-memory repository:

   ```python
   from typing import Optional, list
   from uuid import UUID

   class MemoryStorage:
       def __init__(self):
           self._tasks: dict[UUID, TodoTask] = {}

       def create(self, task: TodoTask) -> TodoTask:
           self._tasks[task.id] = task
           return task

       def get_by_id(self, task_id: UUID) -> Optional[TodoTask]:
           return self._tasks.get(task_id)

       def get_all(self) -> list[TodoTask]:
           return list(self._tasks.values())

       def update(self, task: TodoTask) -> TodoTask:
           task.updated_at = datetime.utcnow()
           self._tasks[task.id] = task
           return task

       def delete(self, task_id: UUID) -> bool:
           if task_id in self._tasks:
               del self._tasks[task_id]
               return True
           return False

       def count(self) -> int:
           return len(self._tasks)
   ```

4. Create `app/storage/__init__.py` to export storage and models

### Test Cases

- [ ] `test_task_status_enum_values()` - Status enum values are correct
- [ ] `test_task_priority_enum_values()` - Priority enum values are correct
- [ ] `test_task_model_fields()` - All fields defined with correct defaults
- [ ] `test_storage_create()` - Task creation persists in memory
- [ ] `test_storage_get_by_id()` - Task retrieval by ID
- [ ] `test_storage_get_not_found()` - Non-existent task returns None
- [ ] `test_storage_get_all()` - Returns all stored tasks
- [ ] `test_storage_update()` - Update modifies task and updates timestamp
- [ ] `test_storage_delete()` - Delete removes task from storage
- [ ] `test_storage_count()` - Count returns correct number

### Definition of Done

- [ ] TaskStatus and TaskPriority enums created
- [ ] TodoTask dataclass with all fields per spec
- [ ] MemoryStorage class with CRUD operations
- [ ] All test cases pass
- [ ] Code reviewed and follows constitution principles

### Artifacts Created/Modified

- `app/models/task_status.py` - Enums
- `app/models/task.py` - Task model
- `app/storage/memory_storage.py` - Storage class
- `app/storage/__init__.py` - Exports
- `tests/test_model.py` - Model tests
- `tests/test_storage.py` - Storage tests

---

## CONSOLE-002: CLI Menu & Application Loop

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - API Endpoints (adapted for CLI)
**Plan Reference:** todo-crud/plan.md - Architecture Overview

### Description

Implement the main CLI menu system and application loop that orchestrates all user interactions.

### Preconditions

- CONSOLE-001 completed (data model available)

### Expected Output

- Functional main menu with options
- Application loop that runs until exit
- Clean separation between menu display and action handling

### Implementation Steps

1. Create `app/ui/menu.py` with menu system:

   ```python
   from enum import Enum

   class MenuOption(str, Enum):
       ADD_TASK = "1"
       VIEW_TASKS = "2"
       UPDATE_TASK = "3"
       DELETE_TASK = "4"
       MARK_COMPLETE = "5"
       MARK_INCOMPLETE = "6"
       EXIT = "7"

   def display_main_menu() -> None:
       print("\n=== Todo Application ===")
       print("1. Add Task")
       print("2. View Tasks")
       print("3. Update Task")
       print("4. Delete Task")
       print("5. Mark Task Complete")
       print("6. Mark Task Incomplete")
       print("7. Exit")
       print("=======================")
   ```

2. Create `app/ui/input_handler.py` for user input:

   ```python
   from typing import Optional
   from app.ui.menu import MenuOption

   def get_user_choice() -> MenuOption:
       while True:
           choice = input("Enter your choice (1-7): ").strip()
           if choice in [opt.value for opt in MenuOption]:
               return MenuOption(choice)
           print("Invalid choice. Please enter 1-7.")
   ```

3. Create `app/application.py` with main loop:

   ```python
   from app.storage.memory_storage import MemoryStorage
   from app.ui.menu import display_main_menu, MenuOption
   from app.ui.input_handler import get_user_choice

   class TodoApplication:
       def __init__(self):
           self.storage = MemoryStorage()

       def run(self) -> None:
           while True:
               display_main_menu()
               choice = get_user_choice()

               if choice == MenuOption.ADD_TASK:
                   self._handle_add_task()
               elif choice == MenuOption.VIEW_TASKS:
                   self._handle_view_tasks()
               elif choice == MenuOption.UPDATE_TASK:
                   self._handle_update_task()
               elif choice == MenuOption.DELETE_TASK:
                   self._handle_delete_task()
               elif choice == MenuOption.MARK_COMPLETE:
                   self._handle_mark_complete()
               elif choice == MenuOption.MARK_INCOMPLETE:
                   self._handle_mark_incomplete()
               elif choice == MenuOption.EXIT:
                   print("Goodbye!")
                   break

       def _handle_add_task(self) -> None:
           pass  # Implement in CONSOLE-003

       def _handle_view_tasks(self) -> None:
           pass  # Implement in CONSOLE-004

       def _handle_update_task(self) -> None:
           pass  # Implement in CONSOLE-005

       def _handle_delete_task(self) -> None:
           pass  # Implement in CONSOLE-006

       def _handle_mark_complete(self) -> None:
           pass  # Implement in CONSOLE-007

       def _handle_mark_incomplete(self) -> None:
           pass  # Implement in CONSOLE-007
   ```

4. Update `main.py` to launch application:

   ```python
   from app.application import TodoApplication

   def main():
       app = TodoApplication()
       app.run()

   if __name__ == "__main__":
       main()
   ```

### Test Cases

- [ ] `test_menu_option_enum()` - MenuOption values are correct
- [ ] `test_display_main_menu()` - Menu displays all options
- [ ] `test_get_user_choice_valid()` - Valid input returns correct option
- [ ] `test_get_user_choice_invalid()` - Invalid input prompts retry
- [ ] `test_application_loop_runs()` - Loop starts and can be stopped
- [ ] `test_application_exit()` - Exit option terminates loop

### Definition of Done

- [ ] Main menu displays all 7 options
- [ ] User input loop works correctly
- [ ] Invalid input handled gracefully
- [ ] Application can exit cleanly
- [ ] Handler methods stubs ready for implementation
- [ ] All test cases pass

### Artifacts Created/Modified

- `app/ui/menu.py` - Menu display
- `app/ui/input_handler.py` - Input handling
- `app/application.py` - Main application class
- `main.py` - Entry point
- `tests/test_menu.py` - Menu tests
- `tests/test_application.py` - Application tests

---

## CONSOLE-003: Add Task Functionality

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - REQ-1 (Create Todo Task)
**Plan Reference:** todo-crud/plan.md - TaskService.create()

### Description

Implement the Add Task functionality with all required fields and proper validation.

### Preconditions

- CONSOLE-001 completed (data model available)
- CONSOLE-002 completed (application loop available)

### Expected Output

- Users can create tasks with title (required), description, priority, category, and due date (all optional)
- Tasks are persisted to in-memory storage
- Appropriate feedback displayed to user

### Implementation Steps

1. Add input validation helper to `app/ui/input_handler.py`:

   ```python
   def get_non_empty_string(prompt: str) -> str:
       while True:
           value = input(prompt).strip()
           if value:
               return value
           print("This field is required. Please try again.")

   def get_optional_string(prompt: str) -> str:
       return input(prompt).strip() or None

   def get_task_priority() -> TaskPriority:
       print("\nSelect Priority:")
       for i, priority in enumerate(TaskPriority, 1):
           print(f"{i}. {priority.value}")
       while True:
           choice = input("Enter choice (1-4, default=2): ").strip()
           if not choice:
               return TaskPriority.MEDIUM
           try:
               idx = int(choice) - 1
               return list(TaskPriority)[idx]
           except (ValueError, IndexError):
               print("Invalid choice. Please enter 1-4.")

   def get_task_status() -> TaskStatus:
       # Similar to priority selector
       pass

   def get_yes_no(prompt: str) -> bool:
       while True:
           response = input(f"{prompt} (y/n): ").strip().lower()
           if response in ['y', 'yes']:
               return True
           elif response in ['n', 'no']:
               return False
           print("Please enter 'y' or 'n'.")
   ```

2. Implement `_handle_add_task()` in `app/application.py`:

   ```python
   from app.models.task import TodoTask
   from app.models.task_status import TaskStatus, TaskPriority
   from datetime import datetime

   def _handle_add_task(self) -> None:
       print("\n--- Add New Task ---")

       # Get required title
       title = get_non_empty_string("Enter task title: ")

       # Get optional description
       description = get_optional_string("Enter description (optional): ")

       # Get optional priority
       priority = get_task_priority()

       # Get optional category
       category = get_optional_string("Enter category (optional): ")

       # Get optional due date
       due_date = None
       if get_yes_no("Do you want to set a due date?"):
           due_date = get_date_input()

       # Create and store task
       task = TodoTask(
           title=title,
           description=description,
           priority=priority,
           category=category,
           due_date=due_date
       )

       created = self.storage.create(task)
       print(f"\nTask created successfully! ID: {created.id}")
   ```

3. Add date input helper:

   ```python
   def get_date_input() -> Optional[datetime]:
       print("Enter due date (YYYY-MM-DD): ")
       while True:
           date_str = input().strip()
           try:
               return datetime.strptime(date_str, "%Y-%m-%d")
           except ValueError:
               print("Invalid date format. Please use YYYY-MM-DD.")
   ```

### Test Cases

- [ ] `test_add_task_with_title_only()` - Task created with defaults
- [ ] `test_add_task_with_all_fields()` - Task created with all fields
- [ ] `test_add_task_empty_title_rejected()` - Empty title prompts retry
- [ ] `test_add_task_duplicate_titles_allowed()` - Duplicate titles work
- [ ] `test_add_task_priority_selection()` - Priority selection works
- [ ] `test_add_task_due_date_parsing()` - Due date parsed correctly
- [ ] `test_storage_receives_task()` - Task persisted in storage

### Definition of Done

- [ ] Title input is required and validated
- [ ] Description is optional
- [ ] Priority selection works (default MEDIUM)
- [ ] Category is optional
- [ ] Due date is optional with proper parsing
- [ ] Task persisted to storage with auto-generated ID and timestamps
- [ ] User feedback displayed on success
- [ ] All test cases pass

### Artifacts Created/Modified

- `app/ui/input_handler.py` - Extended with validation helpers
- `app/application.py` - _handle_add_task() implemented
- `tests/test_add_task.py` - Add task tests

---

## CONSOLE-004: View Task List Functionality

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - REQ-3 (List Todo Tasks)
**Plan Reference:** todo-crud/plan.md - TaskService.list()

### Description

Implement the View Tasks functionality to display all tasks in a readable format.

### Preconditions

- CONSOLE-001 completed (data model available)
- CONSOLE-002 completed (application loop available)

### Expected Output

- All tasks displayed in formatted output
- Empty state handled gracefully
- Tasks show all relevant fields

### Implementation Steps

1. Create `app/ui/display.py` for formatted output:

   ```python
   from typing import Optional
   from datetime import datetime
   from app.models.task import TodoTask

   def format_task_for_display(task: TodoTask) -> str:
       status_icon = "[x]" if task.status == TaskStatus.COMPLETED else "[ ]"
       due_date_str = task.due_date.strftime("%Y-%m-%d") if task.due_date else "None"
       desc_str = f"\n  Description: {task.description}" if task.description else ""

       return (
           f"{status_icon} [{task.priority.value}] {task.title}\n"
           f"  ID: {task.id}\n"
           f"  Status: {task.status.value}\n"
           f"  Priority: {task.priority.value}\n"
           f"  Category: {task.category or 'None'}\n"
           f"  Due Date: {due_date_str}\n"
           f"  Created: {task.created_at.strftime('%Y-%m-%d %H:%M')}\n"
           f"  Updated: {task.updated_at.strftime('%Y-%m-%d %H:%M')}"
           f"{desc_str}"
       )

   def display_task_list(tasks: list[TodoTask]) -> None:
       if not tasks:
           print("\nNo tasks found. Add some tasks to get started!")
           return

       print(f"\n=== Tasks ({len(tasks)} total) ===\n")
       for i, task in enumerate(tasks, 1):
           print(f"{i}. {format_task_for_display(task)}")
           print()

   def display_single_task(task: TodoTask) -> None:
       print(f"\n{fmt_task_for_display(task)}")
   ```

2. Implement `_handle_view_tasks()` in `app/application.py`:

   ```python
   from app.ui.display import display_task_list

   def _handle_view_tasks(self) -> None:
       tasks = self.storage.get_all()
       display_task_list(tasks)
   ```

### Test Cases

- [ ] `test_view_empty_list()` - Empty storage shows empty message
- [ ] `test_view_single_task()` - Single task displays correctly
- [ ] `test_view_multiple_tasks()` - Multiple tasks display in order
- [ ] `test_view_task_formatting()` - Task fields formatted correctly
- [ ] `test_view_completed_task_icon()` - Completed task shows [x]
- [ ] `test_view_pending_task_icon()` - Pending task shows [ ]
- [ ] `test_view_optional_fields()` - Optional fields show "None"

### Definition of Done

- [ ] All tasks displayed with numbered list
- [ ] Empty state handled with helpful message
- [ ] Task format shows: status icon, title, ID, status, priority, category, due date, timestamps
- [ ] Description shown on separate line if present
- [ ] All test cases pass

### Artifacts Created/Modified

- `app/ui/display.py` - Display formatting
- `app/application.py` - _handle_view_tasks() implemented
- `tests/test_view_tasks.py` - View task tests

---

## CONSOLE-005: Update Task Functionality

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - REQ-4 (Update Todo Task)
**Plan Reference:** todo-crud/plan.md - TaskService.update()

### Description

Implement the Update Task functionality allowing users to modify any task field.

### Preconditions

- CONSOLE-001 completed (data model available)
- CONSOLE-002 completed (application loop available)
- CONSOLE-003 completed (add task available for testing)

### Expected Output

- Users can select a task by ID
- Users can update any subset of fields (title, description, priority, category, due date)
- Updated timestamp changes
- Appropriate feedback displayed

### Implementation Steps

1. Add task selection helper to `app/ui/input_handler.py`:

   ```python
   def select_task(tasks: list[TodoTask]) -> Optional[TodoTask]:
       if not tasks:
           print("No tasks available.")
           return None

       print("\nSelect a task:")
       for i, task in enumerate(tasks, 1):
           print(f"{i}. {task.title} (ID: {task.id})")
       print(f"{len(tasks)+1}. Cancel")

       while True:
           choice = input("Enter task number: ").strip()
           try:
               idx = int(choice) - 1
               if idx == len(tasks):
                   return None
               if 0 <= idx < len(tasks):
                   return tasks[idx]
           except ValueError:
               pass
           print("Invalid selection. Please enter a valid number.")

   def get_task_id_from_input() -> Optional[UUID]:
       task_id_str = input("Enter task ID (or 'c' to cancel): ").strip()
       if task_id_str.lower() == 'c':
           return None
       try:
           return UUID(task_id_str)
       except ValueError:
           print("Invalid UUID format.")
           return None
   ```

2. Implement update field helpers in `app/ui/input_handler.py`:

   ```python
   def ask_update_field(field_name: str, current_value) -> tuple[bool, Any]:
       prompt = f"Enter new {field_name} (or press Enter to keep current): "
       new_value = input(prompt).strip()
       if new_value:
           return True, new_value
       return False, current_value
   ```

3. Implement `_handle_update_task()` in `app/application.py`:

   ```python
   from uuid import UUID
   from app.models.task_status import TaskStatus, TaskPriority

   def _handle_update_task(self) -> None:
       print("\n--- Update Task ---")

       # Get task by ID
       task_id = get_task_id_from_input()
       if not task_id:
           return

       task = self.storage.get_by_id(task_id)
       if not task:
           print(f"Task with ID {task_id} not found.")
           return

       print(f"\nCurrent task: {task.title}")
       print("Leave fields blank to keep current values.")

       # Update title
       new_title = input("Enter new title: ").strip()
       if new_title:
           task.title = new_title

       # Update description
       new_desc = input("Enter new description: ").strip()
       task.description = new_desc if new_desc else None

       # Update priority
       print(f"Current priority: {task.priority.value}")
       if get_yes_no("Change priority?"):
           task.priority = get_task_priority()

       # Update category
       new_category = input("Enter new category: ").strip()
       task.category = new_category if new_category else None

       # Update due date
       if get_yes_no("Change due date?"):
           task.due_date = get_date_input()
       elif get_yes_no("Remove due date?"):
           task.due_date = None

       # Save updated task
       self.storage.update(task)
       print(f"\nTask updated successfully!")
   ```

### Test Cases

- [ ] `test_update_task_title()` - Title updated correctly
- [ ] `test_update_task_description()` - Description updated/cleared
- [ ] `test_update_task_priority()` - Priority updated
- [ ] `test_update_task_category()` - Category updated/cleared
- [ ] `test_update_task_due_date()` - Due date updated/cleared
- [ ] `test_update_nonexistent_task()` - Error for non-existent ID
- [ ] `test_update_partial_fields()` - Only specified fields change
- [ ] `test_update_timestamp_changes()` - Updated_at changes

### Definition of Done

- [ ] Task selected by ID
- [ ] All fields can be updated independently
- [ ] Empty input preserves current value
- [ ] Updated timestamp auto-changes
- [ ] Success/failure feedback displayed
- [ ] All test cases pass

### Artifacts Created/Modified

- `app/ui/input_handler.py` - Extended with task selection
- `app/application.py` - _handle_update_task() implemented
- `tests/test_update_task.py` - Update task tests

---

## CONSOLE-006: Delete Task Functionality

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - REQ-5 (Delete Todo Task)
**Plan Reference:** todo-crud/plan.md - TaskService.delete()

### Description

Implement the Delete Task functionality for permanent task removal.

### Preconditions

- CONSOLE-001 completed (data model available)
- CONSOLE-002 completed (application loop available)

### Expected Output

- Users can delete a task by ID
- Confirmation required before deletion
- Task permanently removed from storage
- Appropriate feedback displayed

### Implementation Steps

1. Implement `_handle_delete_task()` in `app/application.py`:

   ```python
   def _handle_delete_task(self) -> None:
       print("\n--- Delete Task ---")

       # Get task by ID
       task_id = get_task_id_from_input()
       if not task_id:
           return

       task = self.storage.get_by_id(task_id)
       if not task:
           print(f"Task with ID {task_id} not found.")
           return

       # Show task details and confirm
       print(f"\nTask to delete:")
       print(f"  Title: {task.title}")
       print(f"  Status: {task.status.value}")
       print(f"  Priority: {task.priority.value}")

       if not get_yes_no("\nAre you sure you want to delete this task?"):
           print("Delete cancelled.")
           return

       # Delete task
       success = self.storage.delete(task_id)
       if success:
           print(f"\nTask deleted successfully.")
       else:
           print(f"\nFailed to delete task.")
   ```

### Test Cases

- [ ] `test_delete_existing_task()` - Task deleted from storage
- [ ] `test_delete_nonexistent_task()` - Error for non-existent ID
- [ ] `test_delete_confirmation_cancelled()` - Task not deleted on cancel
- [ ] `test_delete_confirmed()` - Task deleted on confirmation
- [ ] `test_delete_after_update()` - Can delete updated task

### Definition of Done

- [ ] Task selected by ID
- [ ] Confirmation required before deletion
- [ ] Task permanently removed from storage
- [ ] Success/failure feedback displayed
- [ ] All test cases pass

### Artifacts Created/Modified

- `app/application.py` - _handle_delete_task() implemented
- `tests/test_delete_task.py` - Delete task tests

---

## CONSOLE-007: Mark Complete/Incomplete

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - REQ-4 (Update Todo Task - Status field)
**Plan Reference:** todo-crud/plan.md - TaskService.update()

### Description

Implement quick status toggle for marking tasks as complete or incomplete.

### Preconditions

- CONSOLE-001 completed (data model available)
- CONSOLE-002 completed (application loop available)

### Expected Output

- Users can mark a task as complete (status = COMPLETED)
- Users can mark a task as incomplete (status = PENDING)
- Status change updates the task

### Implementation Steps

1. Implement `_handle_mark_complete()` in `app/application.py`:

   ```python
   def _handle_mark_complete(self) -> None:
       print("\n--- Mark Task Complete ---")

       task_id = get_task_id_from_input()
       if not task_id:
           return

       task = self.storage.get_by_id(task_id)
       if not task:
           print(f"Task with ID {task_id} not found.")
           return

       task.status = TaskStatus.COMPLETED
       self.storage.update(task)
       print(f"\nTask marked as complete: {task.title}")
   ```

2. Implement `_handle_mark_incomplete()` in `app/application.py`:

   ```python
   def _handle_mark_incomplete(self) -> None:
       print("\n--- Mark Task Incomplete ---")

       task_id = get_task_id_from_input()
       if not task_id:
           return

       task = self.storage.get_by_id(task_id)
       if not task:
           print(f"Task with ID {task_id} not found.")
           return

       task.status = TaskStatus.PENDING
       self.storage.update(task)
       print(f"\nTask marked as incomplete: {task.title}")
   ```

### Test Cases

- [ ] `test_mark_complete_pending()` - Pending task becomes complete
- [ ] `test_mark_complete_already_complete()` - Already complete stays complete
- [ ] `test_mark_incomplete_complete()` - Complete task becomes pending
- [ ] `test_mark_incomplete_already_pending()` - Already pending stays pending
- [ ] `test_mark_complete_nonexistent()` - Error for non-existent ID
- [ ] `test_mark_incomplete_nonexistent()` - Error for non-existent ID
- [ ] `test_status_update_persists()` - Status persists after change

### Definition of Done

- [ ] Mark complete changes status to COMPLETED
- [ ] Mark incomplete changes status to PENDING
- [ ] Task selection by ID works
- [ ] Feedback displayed on success
- [ ] All test cases pass

### Artifacts Created/Modified

- `app/application.py` - _handle_mark_complete() and _handle_mark_incomplete() implemented
- `tests/test_mark_status.py` - Status toggle tests

---

## CONSOLE-008: Input Validation & Error Handling

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - Error Responses
**Plan Reference:** todo-crud/plan.md - Error Handling

### Description

Implement comprehensive input validation and error handling throughout the application.

### Preconditions

- CONSOLE-002 completed (application loop available)

### Expected Output

- All user inputs validated
- Clear error messages for invalid inputs
- Application handles errors gracefully without crashing

### Implementation Steps

1. Create `app/exceptions.py` with custom exceptions:

   ```python
   class TodoAppError(Exception):
       """Base exception for todo application errors."""
       pass

   class TaskNotFoundError(TodoAppError):
       """Raised when a task is not found."""
       pass

   class InvalidInputError(TodoAppError):
       """Raised when user input is invalid."""
       pass

   class ValidationError(TodoAppError):
       """Raised when field validation fails."""
       pass
   ```

2. Add validation functions to `app/ui/input_handler.py`:

   ```python
   from app.exceptions import InvalidInputError, ValidationError

   def validate_title(title: str) -> str:
       if not title:
           raise ValidationError("Title cannot be empty")
       if len(title) > 200:
           raise ValidationError("Title must be 200 characters or less")
       return title.strip()

   def validate_description(description: Optional[str]) -> Optional[str]:
       if description is not None and len(description) > 5000:
           raise ValidationError("Description must be 5000 characters or less")
       return description.strip() if description else None

   def validate_uuid(value: str) -> UUID:
       try:
           return UUID(value)
       except ValueError:
           raise InvalidInputError(f"Invalid UUID: {value}")

   def validate_choice(choice: str, max_option: int) -> int:
       try:
           option = int(choice)
           if 1 <= option <= max_option:
               return option
           raise InvalidInputError(f"Please enter a number between 1 and {max_option}")
       except ValueError:
           raise InvalidInputError("Please enter a valid number")
   ```

3. Add error handling wrapper in `app/application.py`:

   ```python
   from app.exceptions import TodoAppError, TaskNotFoundError, ValidationError

   def run_with_error_handling(self) -> None:
       while True:
           try:
               self.run()
           except KeyboardInterrupt:
               print("\n\nReceived interrupt signal. Exiting...")
               break
           except Exception as e:
               print(f"\nAn unexpected error occurred: {e}")
               print("Please try again or restart the application.")
   ```

4. Update handlers to use validation:

   ```python
   def _handle_add_task(self) -> None:
       try:
           title = validate_title(get_non_empty_string("Enter task title: "))
           # ... rest of implementation
       except ValidationError as e:
           print(f"Validation error: {e}")
   ```

### Test Cases

- [ ] `test_validate_title_empty()` - Empty title raises error
- [ ] `test_validate_title_too_long()` - Title > 200 chars raises error
- [ ] `test_validate_description_too_long()` - Description > 5000 raises error
- [ ] `test_validate_uuid_invalid()` - Invalid UUID raises error
- [ ] `test_validate_choice_out_of_range()` - Out of range raises error
- [ ] `test_error_handling_display()` - Errors display user-friendly messages
- [ ] `test_keyboard_interrupt_handled()` - Ctrl+C exits gracefully

### Definition of Done

- [ ] Title validation (required, max 200 chars)
- [ ] Description validation (optional, max 5000 chars)
- [ ] UUID validation for task IDs
- [ ] Menu choice validation
- [ ] User-friendly error messages
- [ ] Graceful error recovery
- [ ] All test cases pass

### Artifacts Created/Modified

- `app/exceptions.py` - Custom exceptions
- `app/ui/input_handler.py` - Validation functions
- `app/application.py` - Error handling wrapper
- `tests/test_validation.py` - Validation tests
- `tests/test_error_handling.py` - Error handling tests

---

## CONSOLE-009: Application Startup & Exit Flow

**Feature:** Console Todo Application
**Spec Reference:** todo-crud/spec.md - Non-Functional Requirements
**Plan Reference:** todo-crud/plan.md - Architecture Overview

### Description

Implement clean startup and exit flows with proper resource management.

### Preconditions

- All previous tasks completed

### Expected Output

- Clean startup message
- Graceful exit handling
- Proper cleanup of resources
- Support for command-line arguments (optional)

### Implementation Steps

1. Update `main.py` with full startup/exit:

   ```python
   import sys
   import argparse
   from app.application import TodoApplication
   from app.storage.memory_storage import MemoryStorage

   def parse_arguments():
       parser = argparse.ArgumentParser(description="Todo Application")
       parser.add_argument(
           "--demo",
           action="store_true",
           help="Run with sample data"
       )
       return parser.parse_args()

   def main():
       args = parse_arguments()

       print("========================================")
       print("       Welcome to Todo App!")
       print("========================================")

       app = TodoApplication()

       if args.demo:
           _load_demo_data(app.storage)

       try:
           app.run()
       except KeyboardInterrupt:
           print("\n\nShutting down gracefully...")
       finally:
           print("Thank you for using Todo App. Goodbye!")

   def _load_demo_data(storage: MemoryStorage) -> None:
       """Load demo data for testing."""
       from app.models.task import TodoTask
       from app.models.task_status import TaskStatus, TaskPriority
       from datetime import datetime, timedelta

       demo_tasks = [
           TodoTask(
               title="Learn Python",
               description="Complete Python tutorial exercises",
               priority=TaskPriority.HIGH,
               category="Education",
               due_date=datetime.utcnow() + timedelta(days=7)
           ),
           TodoTask(
               title="Buy groceries",
               description="Milk, Bread, Eggs",
               priority=TaskPriority.MEDIUM,
               category="Personal",
               status=TaskStatus.COMPLETED
           ),
           TodoTask(
               title="Prepare presentation",
               priority=TaskPriority.URGENT,
               category="Work",
               due_date=datetime.utcnow() + timedelta(days=1)
           ),
       ]

       for task in demo_tasks:
           storage.create(task)

       print(f"\nLoaded {len(demo_tasks)} demo tasks.")
   ```

2. Update `app/application.py` with startup/shutdown:

   ```python
   class TodoApplication:
       def __init__(self, storage: Optional[MemoryStorage] = None):
           self.storage = storage or MemoryStorage()
           self._running = False

       def start(self) -> None:
           """Public method to start the application."""
       ```

3. Add integration test for full flow:

   ```python
   def test_full_application_flow():
       """Test complete application workflow."""
       # Create app
       app = TodoApplication()

       # Add tasks
       app._handle_add_task()  # Mock input

       # Verify storage has tasks
       tasks = app.storage.get_all()
       assert len(tasks) > 0

       # Update task
       app._handle_update_task()

       # View tasks
       app._handle_view_tasks()

       # Mark complete
       app._handle_mark_complete()

       # Delete task
       app._handle_delete_task()
   ```

### Test Cases

- [ ] `test_startup_message()` - Welcome message displayed
- [ ] `test_exit_flow()` - Exit option stops application
- [ ] `test_keyboard_interrupt_exit()` - Ctrl+C exits cleanly
- [ ] `test_demo_mode_loads_data()` - --demo flag loads sample data
- [ ] `test_full_workflow()` - Complete add → view → update → complete → delete
- [ ] `test_multiple_tasks_workflow()` - Multiple tasks managed correctly

### Definition of Done

- [ ] Welcome message on startup
- [ ] Graceful exit on option 7
- [ ] Ctrl+C handled gracefully
- [ ] --demo flag works for testing
- [ ] All resources cleaned up on exit
- [ ] Integration tests pass
- [ ] All test cases pass

### Artifacts Created/Modified

- `main.py` - Full startup/exit with argparse
- `app/application.py` - start() method, cleanup
- `tests/test_integration.py` - Full workflow tests
- `tests/test_startup.py` - Startup/exit tests

---

## Task Summary

| Task | Name | Spec Ref | Status |
|------|------|----------|--------|
| CONSOLE-001 | Task Data Model & Storage | Data Model | [X] Complete |
| CONSOLE-002 | CLI Menu & Application Loop | API Endpoints | [X] Complete |
| CONSOLE-003 | Add Task Functionality | REQ-1 | [X] Complete |
| CONSOLE-004 | View Task List | REQ-3 | [X] Complete |
| CONSOLE-005 | Update Task | REQ-4 | [X] Complete |
| CONSOLE-006 | Delete Task | REQ-5 | [X] Complete |
| CONSOLE-007 | Mark Complete/Incomplete | REQ-4 | [X] Complete |
| CONSOLE-008 | Input Validation & Error Handling | Error Responses | [X] Complete |
| CONSOLE-009 | Application Startup & Exit Flow | NFRs | [X] Complete |

## Reference Links

- Spec: `specs/todo-crud/spec.md`
- Plan: `specs/todo-crud/plan.md`
- Phase Index: `specs/phase-i/index.md`
