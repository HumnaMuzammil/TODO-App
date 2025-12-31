# Phase I Console Implementation Tasks

**Based on:** PLAN.md (Technical Plan)
**Status:** Ready for Implementation
**Total Tasks:** 20

## Task Dependency Graph

```
TASK-001 (Task Model)
    │
    ├── TASK-002 (TaskList Storage)
    │       │
    │       ├── TASK-003 (Input Validation Utils)
    │       │       │
    │       │       ├── TASK-004 (Menu Display)
    │       │       │       │
    │       │       │       ├── TASK-005 (App Loop Skeleton)
    │       │       │       │       │
    │       │       │       │       ├── TASK-006 (Add Task)
    │       │       │       │       │       │
    │       │       │       │       │       ├── TASK-007 (View Tasks)
    │       │       │       │       │       │       │
    │       │       │       │       │       │       ├── TASK-008 (Update Task)
    │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       ├── TASK-009 (Delete Task)
    │       │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       │       ├── TASK-010 (Toggle Complete)
    │       │       │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       │       │       ├── TASK-011 (Error Handling)
    │       │       │       │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       │       │       │       ├── TASK-012 (Startup/Shutdown)
    │       │       │       │       │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       │       │       │       │       └── TASK-013 (Integration Tests)
    │       │       │       │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       │       │       │       └── TASK-014 (Input Validation Tests)
    │       │       │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       │       │       └── TASK-15 (App Tests)
    │       │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       │       └── TASK-16 (Delete Confirmation)
    │       │       │       │       │       │       │       │
    │       │       │       │       │       │       │       └── TASK-17 (View Empty List)
    │       │       │       │       │       │       │
    │       │       │       │       │       │       └── TASK-18 (Update Validation)
    │       │       │       │       │       │
    │       │       │       │       │       └── TASK-19 (Add Validation)
    │       │       │       │       │
    │       │       │       │       └── TASK-20 (Main Entry Point)
    │       │       │       │
    │       │       │       └── TASK-21 (Coverage & Final Tests)
    │       │       │
    │       │       └── TASK-22 (Repository Tests)
    │       │
    │       └── TASK-23 (Service Layer)
    │
    └── TASK-24 (Model Tests)
```

---

## TASK-001: Task Data Model

**Feature:** Phase I Console
**Plan Reference:** Section 2 - In-Memory Data Structures
**Spec Reference:** Data Model - Task Entity

### Description

Implement the Task dataclass with field validation.

### Preconditions

- None

### Expected Output

- Task class with id, description, is_complete fields
- Validation in __post_init__ for empty/whitespace and >200 char descriptions
- to_dict() method for display

### Artifacts

- `todo_console/models/task.py`

### Implementation

```python
from dataclasses import dataclass

@dataclass
class Task:
    id: int
    description: str
    is_complete: bool = False

    def __post_init__(self):
        if not self.description or not self.description.strip():
            raise ValueError("Task description cannot be empty.")
        if len(self.description.strip()) > 200:
            raise ValueError("Task description cannot exceed 200 characters.")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "description": self.description,
            "is_complete": self.is_complete,
        }
```

### Test Cases

- [ ] Task creation with all fields
- [ ] Default is_complete is False
- [ ] Empty description raises ValueError
- [ ] Whitespace-only description raises ValueError
- [ ] Description > 200 chars raises ValueError
- [ ] to_dict() returns correct structure

---

## TASK-002: TaskList In-Memory Storage

**Feature:** Phase I Console
**Plan Reference:** Section 2 - In-Memory Data Structures
**Spec Reference:** Data Model - In-Memory Storage

### Description

Implement the TaskList class for in-memory CRUD operations with sequential ID generation.

### Preconditions

- TASK-001 complete (Task class exists)

### Expected Output

- TaskList class with add, get_all, get_by_id, update, delete, toggle, count methods
- Sequential ID generation starting at 1
- Stable IDs after deletion (IDs never reused)

### Artifacts

- `todo_console/repositories/task_repository.py`

### Implementation

```python
from typing import Optional
from todo_console.models.task import Task

class TaskList:
    def __init__(self):
        self._tasks: list[Task] = []
        self._next_id: int = 1

    def add(self, description: str) -> Task:
        task = Task(id=self._next_id, description=description, is_complete=False)
        self._tasks.append(task)
        self._next_id += 1
        return task

    def get_all(self) -> list[Task]:
        return self._tasks.copy()

    def get_by_id(self, task_id: int) -> Optional[Task]:
        for task in self._tasks:
            if task.id == task_id:
                return task
        return None

    def update(self, task_id: int, new_description: str) -> Task:
        task = self.get_by_id(task_id)
        if task:
            task.description = new_description
            return task
        raise ValueError("Task not found.")

    def delete(self, task_id: int) -> bool:
        for i, task in enumerate(self._tasks):
            if task.id == task_id:
                del self._tasks[i]
                return True
        return False

    def toggle(self, task_id: int) -> Task:
        task = self.get_by_id(task_id)
        if task:
            task.is_complete = not task.is_complete
            return task
        raise ValueError("Task not found.")

    def count(self) -> int:
        return len(self._tasks)
```

### Test Cases

- [ ] Add task gets sequential ID (1, 2, 3...)
- [ ] get_all returns empty list when no tasks
- [ ] get_by_id returns task when exists
- [ ] get_by_id returns None when not exists
- [ ] update modifies description
- [ ] delete removes task and returns True
- [ ] delete returns False when not found
- [ ] toggle switches is_complete status
- [ ] count returns correct number
- [ ] Deleted task IDs are NOT reused

---

## TASK-003: Input Validation Utilities

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** Error Cases (EC-3, EC-4, EC-5)

### Description

Implement utility functions for CLI input validation.

### Preconditions

- None

### Expected Output

- get_int_input(min, max) - returns int in range, with error messages
- get_optional_string() - returns trimmed string (can be empty)
- get_confirmation() - returns bool for y/n, reprompts on invalid

### Artifacts

- `todo_console/ui/input_utils.py`

### Implementation

```python
from typing import Optional

def get_int_input(prompt: str, min_val: int, max_val: int) -> int:
    while True:
        try:
            value = int(input(prompt).strip())
            if min_val <= value <= max_val:
                return value
            print(f"Error: Please enter a number between {min_val} and {max_val}.")
        except ValueError:
            print("Error: Please enter a valid number.")

def get_optional_string(prompt: str) -> str:
    return input(prompt).strip()

def get_confirmation(prompt: str) -> bool:
    while True:
        response = input(prompt).strip().lower()
        if response in ('y', 'yes'):
            return True
        if response in ('n', 'no'):
            return False
        print("Error: Please enter 'y' for yes or 'n' for no.")
```

### Test Cases

- [ ] Valid integer accepted
- [ ] Integer below min rejected with error
- [ ] Integer above max rejected with error
- [ ] Non-numeric input rejected
- [ ] Empty string returned as-is
- [ ] 'y' returns True
- [ ] 'yes' returns True
- [ ] 'n' returns False
- [ ] 'no' returns False
- [ ] Invalid input reprompts

---

## TASK-004: Menu Display Functions

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** CLI Interaction Flow

### Description

Implement functions to display menus and task lists.

### Preconditions

- TASK-001 complete (Task class exists)

### Expected Output

- display_main_menu() - prints 6-option menu
- display_tasks(tasks) - prints formatted task list
- display_success(message) - prints success message
- display_error(message) - prints error message

### Artifacts

- `todo_console/ui/menu.py`

### Implementation

```python
from todo_console.models.task import Task

def display_main_menu():
    print("""
=== TODO LIST ===
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Toggle Complete
6. Exit

Enter your choice (1-6):""".strip())

def display_tasks(tasks: list[Task]):
    print("\n=== MY TASKS ===")
    if not tasks:
        print("No tasks found.")
    else:
        for task in tasks:
            status = "[x]" if task.is_complete else "[ ]"
            print(f"[#{task.id}] {status} {task.description}")
    print(f"\nTotal tasks: {len(tasks)}")

def display_success(message: str):
    print(f"\n{message}")

def display_error(message: str):
    print(f"\nError: {message}")
```

### Test Cases

- [ ] Main menu displays with 6 options
- [ ] Empty task list shows "No tasks found"
- [ ] Tasks display with ID, status, description
- [ ] Incomplete tasks show [ ]
- [ ] Complete tasks show [x]
- [ ] Total count displayed
- [ ] Success message formatted correctly
- [ ] Error message formatted correctly

---

## TASK-005: Application Loop Skeleton

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** Application Lifecycle - Runtime

### Description

Implement the TodoApp class with the main loop skeleton.

### Preconditions

- TASK-003 complete (input utilities)
- TASK-004 complete (menu display)

### Expected Output

- TodoApp class with run() method
- Main loop that displays menu, gets choice, dispatches to handlers
- Handler methods for each menu option (stubs)

### Artifacts

- `todo_console/app.py`

### Implementation

```python
from todo_console.models.task import Task
from todo_console.repositories.task_repository import TaskList
from todo_console.ui.menu import display_main_menu, display_error
from todo_console.ui.input_utils import get_int_input

class TodoApp:
    def __init__(self):
        self._task_list = TaskList()
        self._running = False

    def run(self):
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

    def _handle_add(self):
        pass  # Stub

    def _handle_view(self):
        pass  # Stub

    def _handle_update(self):
        pass  # Stub

    def _handle_delete(self):
        pass  # Stub

    def _handle_toggle(self):
        pass  # Stub

    def _handle_exit(self):
        self._running = False
```

### Test Cases

- [ ] App initializes with empty task list
- [ ] Loop runs until exit
- [ ] Choice 6 exits loop
- [ ] All handler stubs exist

---

## TASK-006: Add Task Functionality

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** US-1 (Add Task), AC-1

### Description

Implement _handle_add() to add new tasks.

### Preconditions

- TASK-005 complete (app skeleton)

### Expected Output

- _handle_add() prompts for description
- Validates input (not empty, <= 200 chars)
- Creates task with next ID
- Displays confirmation with task ID

### Artifacts

- Modify `todo_console/app.py`

### Implementation

```python
def _handle_add(self):
    description = input("Enter task description: ").strip()
    try:
        task = self._task_list.add(description)
        print(f"\nTask #{task.id} added.")
    except ValueError as e:
        print(f"\nError: {e}")
```

### Test Cases

- [ ] Valid description creates task
- [ ] Task gets correct sequential ID
- [ ] Empty description shows error
- [ ] Whitespace-only shows error
- [ ] Too long description shows error
- [ ] Confirmation message includes task ID
- [ ] New task defaults to incomplete

---

## TASK-007: View Tasks Functionality

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** US-2 (View Tasks), AC-2

### Description

Implement _handle_view() to display all tasks.

### Preconditions

- TASK-005 complete (app skeleton)

### Expected Output

- _handle_view() calls display_tasks with all tasks
- Empty list shows "No tasks found"
- Tasks show ID, status, description
- Total count displayed

### Artifacts

- Modify `todo_console/app.py`

### Implementation

```python
def _handle_view(self):
    tasks = self._task_list.get_all()
    display_tasks(tasks)
```

### Test Cases

- [ ] Empty list shows "No tasks found"
- [ ] Tasks displayed with correct format
- [ ] Incomplete tasks show [ ]
- [ ] Complete tasks show [x]
- [ ] Total count correct
- [ ] Tasks in creation order

---

## TASK-008: Update Task Functionality

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** US-3 (Update Task), AC-3

### Description

Implement _handle_update() to modify task descriptions.

### Preconditions

- TASK-005 complete (app skeleton)

### Expected Output

- _handle_update() prompts for task ID
- Validates task exists
- Prompts for new description (optional)
- Empty new description keeps original
- Displays confirmation

### Artifacts

- Modify `todo_console/app.py`

### Implementation

```python
def _handle_update(self):
    if self._task_list.count() == 0:
        print("Error: No tasks available. Add a task first.")
        return

    task_id = get_int_input("Enter task number to update: ", 1, 999)
    new_description = get_optional_string(
        "Enter new description (or press Enter to keep current): "
    )

    try:
        task = self._task_list.update(task_id, new_description)
        print(f"\nTask #{task.id} updated.")
    except ValueError:
        print("Error: Task not found. Please enter a valid task number.")
```

### Test Cases

- [ ] Valid ID updates description
- [ ] Empty new description keeps original
- [ ] Non-existent ID shows error
- [ ] Empty task list shows error
- [ ] Status unchanged after update
- [ ] Only specified task modified

---

## TASK-009: Delete Task Functionality

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** US-4 (Delete Task), AC-4

### Description

Implement _handle_delete() to remove tasks with confirmation.

### Preconditions

- TASK-005 complete (app skeleton)

### Expected Output

- _handle_delete() prompts for task ID
- Validates task exists
- Prompts for confirmation (y/n)
- Deletes on 'y', cancels on 'n'
- Displays confirmation

### Artifacts

- Modify `todo_console/app.py`

### Implementation

```python
def _handle_delete(self):
    if self._task_list.count() == 0:
        print("Error: No tasks available. Add a task first.")
        return

    task_id = get_int_input("Enter task number to delete: ", 1, 999)
    if get_confirmation("Are you sure you want to delete this task? (y/n): "):
        if self._task_list.delete(task_id):
            print("Task deleted.")
        else:
            print("Error: Task not found. Please enter a valid task number.")
```

### Test Cases

- [ ] Valid ID with 'y' deletes task
- [ ] Valid ID with 'n' cancels deletion
- [ ] Non-existent ID shows error
- [ ] Empty task list shows error
- [ ] Invalid confirmation reprompts
- [ ] Remaining tasks keep original IDs

---

## TASK-010: Toggle Complete Functionality

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** US-5 (Toggle Complete), AC-5

### Description

Implement _handle_toggle() to switch task completion status.

### Preconditions

- TASK-005 complete (app skeleton)

### Expected Output

- _handle_toggle() prompts for task ID
- Validates task exists
- Toggles is_complete status
- Displays new status (Complete/Incomplete)

### Artifacts

- Modify `todo_console/app.py`

### Implementation

```python
def _handle_toggle(self):
    if self._task_list.count() == 0:
        print("Error: No tasks available. Add a task first.")
        return

    task_id = get_int_input("Enter task number to toggle: ", 1, 999)
    try:
        task = self._task_list.toggle(task_id)
        status = "Complete" if task.is_complete else "Incomplete"
        print(f"\nTask #{task.id} marked as {status}.")
    except ValueError:
        print("Error: Task not found. Please enter a valid task number.")
```

### Test Cases

- [ ] Incomplete becomes Complete
- [ ] Complete becomes Incomplete
- [ ] Non-existent ID shows error
- [ ] Empty task list shows error
- [ ] Description unchanged
- [ ] Confirmation message shows new status

---

## TASK-011: Error Handling Integration

**Feature:** Phase I Console
**Plan Reference:** Section 6 - Error Handling Strategy
**Spec Reference:** Error Cases (EC-1 through EC-5)

### Description

Ensure all error cases are handled with proper messages.

### Preconditions

- TASK-006 through TASK-010 complete

### Expected Output

- All 5 error cases handled with specified messages:
  - EC-1: "Error: Task not found. Please enter a valid task number."
  - EC-2: "Error: No tasks available. Add a task first."
  - EC-3: "Error: Task description cannot be empty. Please enter a task description."
  - EC-4: "Error: Invalid choice. Please enter a number between 1 and 6."
  - EC-5: "Error: Please enter 'y' for yes or 'n' for no."

### Artifacts

- Modify `todo_console/app.py`, `todo_console/ui/input_utils.py`

### Implementation

Review all error messages match specification exactly. Update as needed.

### Test Cases

- [ ] Invalid task ID shows EC-1 message
- [ ] Empty list on update shows EC-2 message
- [ ] Empty list on delete shows EC-2 message
- [ ] Empty list on toggle shows EC-2 message
- [ ] Empty task description shows EC-3 message
- [ ] Invalid menu choice shows EC-4 message
- [ ] Invalid delete confirmation shows EC-5 message

---

## TASK-012: Startup and Shutdown Flow

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** Application Lifecycle

### Description

Implement proper startup banner and shutdown message.

### Preconditions

- TASK-005 complete (app skeleton)

### Expected Output

- Startup message: "=== TODO LIST APPLICATION ===" + help text
- Shutdown message: "Goodbye!"
- Clean exit without errors

### Artifacts

- Modify `todo_console/app.py`

### Implementation

```python
def run(self):
    self._running = True
    print("=== TODO LIST APPLICATION ===")
    print("Type 'help' for commands or 'exit' to quit.\n")
    while self._running:
        # ... existing loop ...
    print("\nGoodbye!")
```

### Test Cases

- [ ] Startup banner displays correctly
- [ ] Help text displayed
- [ ] Exit shows "Goodbye!"
- [ ] No errors on clean exit

---

## TASK-013: Integration Tests - Full Workflow

**Feature:** Phase I Console
**Plan Reference:** Section 8 - Testability
**Spec Reference:** All User Stories

### Description

Write integration tests for complete user workflows.

### Preconditions

- All TASK-001 through TASK-012 complete

### Expected Output

- Integration tests covering full CRUD workflows
- Tests verify data integrity through the full stack

### Artifacts

- `tests/test_integration.py`

### Test Cases

- [ ] Add → View → Update → Toggle → Delete workflow
- [ ] Add multiple tasks and verify list order
- [ ] Update preserves status
- [ ] Toggle twice returns to original status
- [ ] Delete confirmation workflow
- [ ] ID stability after deletion

---

## TASK-014: Input Validation Unit Tests

**Feature:** Phase I Console
**Plan Reference:** Section 6 - Error Handling Strategy
**Spec Reference:** Error Cases

### Description

Write unit tests for input validation utilities.

### Preconditions

- TASK-003 complete

### Expected Output

- Unit tests for get_int_input, get_optional_string, get_confirmation

### Artifacts

- `tests/test_input_utils.py`

### Test Cases

- [ ] Valid integer in range accepted
- [ ] Integer below min rejected
- [ ] Integer above max rejected
- [ ] Non-numeric rejected
- [ ] Empty string returned as-is
- [ ] 'y'/'yes' returns True
- [ ] 'n'/'no' returns False
- [ ] Invalid input reprompts

---

## TASK-015: TodoApp Controller Tests

**Feature:** Phase I Console
**Plan Reference:** Section 5 - Separation of Responsibilities
**Spec Reference:** All Features

### Description

Write unit tests for TodoApp class.

### Preconditions

- TASK-005 complete

### Expected Output

- Unit tests for TodoApp initialization and handlers

### Artifacts

- `tests/test_app.py`

### Test Cases

- [ ] App initializes with empty TaskList
- [ ] _handle_add calls TaskList.add
- [ ] _handle_view calls TaskList.get_all
- [ ] _handle_update calls TaskList.update
- [ ] _handle_delete calls TaskList.delete
- [ ] _handle_toggle calls TaskList.toggle
- [ ] _handle_exit sets running to False

---

## TASK-016: Delete Confirmation Test

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** US-4 Delete with Cancellation

### Description

Write test for delete confirmation flow.

### Preconditions

- TASK-009 complete

### Expected Output

- Test verifies 'y' deletes and 'n' cancels

### Artifacts

- `tests/test_app.py`

### Test Cases

- [ ] 'y' confirmation deletes task
- [ ] 'n' confirmation cancels deletion
- [ ] Task still exists after cancelled delete

---

## TASK-017: View Empty List Test

**Feature:** Phase I Console
**Plan Reference:** Section 4 - CLI Control Flow
**Spec Reference:** US-2 View Empty List

### Description

Write test for viewing empty task list.

### Preconditions

- TASK-007 complete

### Expected Output

- Test verifies "No tasks found" message

### Artifacts

- `tests/test_app.py`

### Test Cases

- [ ] Empty list shows "No tasks found"
- [ ] Total tasks shows 0
- [ ] No task items displayed

---

## TASK-018: Update Validation Test

**Feature:** Phase I Console
**Plan Reference:** Section 6 - Error Handling Strategy
**Spec Reference:** US-3 Update with Empty Description

### Description

Write test for update with empty description (keeps original).

### Preconditions

- TASK-008 complete

### Expected Output

- Test verifies empty input preserves original description

### Artifacts

- `tests/test_app.py`

### Test Cases

- [ ] Empty update description keeps original
- [ ] Whitespace update keeps original
- [ ] Valid update changes description

---

## TASK-019: Add Validation Test

**Feature:** Phase I Console
**Plan Reference:** Section 6 - Error Handling Strategy
**Spec Reference:** US-1 Add Empty Task

### Description

Write test for add with invalid description.

### Preconditions

- TASK-006 complete

### Expected Output

- Test verifies empty/whitespace descriptions rejected

### Artifacts

- `tests/test_app.py`

### Test Cases

- [ ] Empty description rejected
- [ ] Whitespace-only rejected
- [ ] Valid description accepted
- [ ] Task not added on error

---

## TASK-020: Main Entry Point

**Feature:** Phase I Console
**Plan Reference:** Section 1 - High-Level Application Structure
**Spec Reference:** Application Lifecycle - Startup

### Description

Create main entry point script.

### Preconditions

- TASK-005 complete

### Expected Output

- `todo_console/main.py` that creates and runs TodoApp

### Artifacts

- `todo_console/main.py`

### Implementation

```python
"""Todo List Console Application"""

from todo_console.app import TodoApp

def main():
    app = TodoApp()
    app.run()

if __name__ == "__main__":
    main()
```

### Test Cases

- [ ] main() exists and can be called
- [ ] Running main() starts application
- [ ] Can import without errors

---

## TASK-021: Coverage Verification and Final Tests

**Feature:** Phase I Console
**Plan Reference:** Section 8 - Testability
**Spec Reference:** Definition of Done

### Description

Run all tests, verify coverage, fix any issues.

### Preconditions

- All TASK-001 through TASK-020 complete

### Expected Output

- All 63+ tests pass
- Overall coverage >85%
- No failing tests

### Artifacts

- Updated test files if needed

### Test Cases

- [ ] pytest runs successfully
- [ ] All tests pass
- [ ] Coverage report shows >85%
- [ ] No syntax errors
- [ ] Application runs without errors

---

## TASK Summary

| ID | Name | Spec Ref | Plan Ref | Status |
|----|------|----------|----------|--------|
| TASK-001 | Task Data Model | Data Model | Section 2 | Pending |
| TASK-002 | TaskList Storage | In-Memory Storage | Section 2 | Pending |
| TASK-003 | Input Validation Utils | Error Cases | Section 4 | Pending |
| TASK-004 | Menu Display | CLI Flow | Section 4 | Pending |
| TASK-005 | App Loop Skeleton | Runtime | Section 4 | Pending |
| TASK-006 | Add Task | US-1, AC-1 | Section 4 | Pending |
| TASK-007 | View Tasks | US-2, AC-2 | Section 4 | Pending |
| TASK-008 | Update Task | US-3, AC-3 | Section 4 | Pending |
| TASK-009 | Delete Task | US-4, AC-4 | Section 4 | Pending |
| TASK-010 | Toggle Complete | US-5, AC-5 | Section 4 | Pending |
| TASK-011 | Error Handling | EC-1 to EC-5 | Section 6 | Pending |
| TASK-012 | Startup/Shutdown | Lifecycle | Section 4 | Pending |
| TASK-013 | Integration Tests | All US | Section 8 | Pending |
| TASK-014 | Input Validation Tests | Error Cases | Section 6 | Pending |
| TASK-015 | App Controller Tests | All Features | Section 5 | Pending |
| TASK-016 | Delete Confirmation Test | US-4 | Section 4 | Pending |
| TASK-017 | View Empty List Test | US-2 | Section 4 | Pending |
| TASK-018 | Update Validation Test | US-3 | Section 6 | Pending |
| TASK-019 | Add Validation Test | US-1 | Section 6 | Pending |
| TASK-020 | Main Entry Point | Startup | Section 1 | Pending |
| TASK-021 | Coverage & Final Tests | DoD | Section 8 | Pending |

---

## Definition of Done (All Tasks)

- [ ] All 21 tasks completed
- [ ] All tests pass (63+ tests)
- [ ] Coverage >85%
- [ ] Application runs without errors
- [ ] All acceptance criteria verified
- [ ] All error cases handled
- [ ] No external dependencies
- [ ] Code follows clean architecture
