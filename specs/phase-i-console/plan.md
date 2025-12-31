# Phase I Console Implementation Plan

**Based on:** phase-i-console/spec.md
**Status:** Draft
**Version:** 1.0

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    main.py (Entry Point)                    │
├─────────────────────────────────────────────────────────────┤
│                    TodoApp (Controller)                     │
│  ├── Display main menu                                     │
│  ├── Handle user input                                     │
│  ├── Route to operations                                   │
│  └── Manage application lifecycle                          │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    TaskService (Business Logic)             │
│  ├── add_task(description)                                 │
│  ├── get_all_tasks()                                       │
│  ├── update_task(id, description)                          │
│  ├── delete_task(id)                                       │
│  └── toggle_task(id)                                       │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    TaskRepository (Data Access)             │
│  ├── _tasks: list[Task]                                    │
│  ├── _next_id: int                                         │
│  └── In-memory CRUD operations                             │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Task (Domain Model)                      │
│  ├── id: int                                               │
│  ├── description: str                                      │
│  └── is_complete: bool                                     │
└─────────────────────────────────────────────────────────────┘
```

## Key Decisions

### DEC-1: Single File vs Multiple Files

**Options Considered:**
- Single file with all code
- Multiple files with clean separation

**Decision:** Multiple files with clean separation

**Rationale:**
- Follows clean architecture principles
- Easier to maintain and test
- Clear separation of concerns
- Scalable if future phases need to build on this

### DEC-2: No External Dependencies

**Options Considered:**
- Use click or argparse for CLI
- Use questionary for prompts
- Pure stdin/stdout

**Decision:** Pure stdin/stdout with standard library only

**Rationale:**
- Specification requires "no external dependencies"
- Maximum portability
- No installation required
- Demonstrates understanding of core Python

### DEC-3: Simple Menu Loop

**Options Considered:**
- Recursive function calls
- While loop with state machine
- Match/case based dispatch

**Decision:** While loop with dictionary dispatch

**Rationale:**
- Clean and readable
- Easy to extend
- Avoids recursion limits
- Standard pattern for CLI applications

### DEC-4: Task ID Stability

**Options Considered:**
- Recalculate IDs after deletion (1, 2, 3...)
- Keep original IDs even after deletion
- Use UUIDs

**Decision:** Keep original IDs

**Rationale:**
- Specification states "remaining tasks keep their original numbers"
- Simpler implementation
- Consistent user experience

## Project Structure

```
todo_console/
├── __init__.py           # Package marker
├── main.py               # Entry point
├── models/
│   ├── __init__.py
│   └── task.py           # Task dataclass
├── services/
│   ├── __init__.py
│   └── task_service.py   # Business logic
├── repositories/
│   ├── __init__.py
│   └── task_repository.py # In-memory storage
├── ui/
│   ├── __init__.py
│   ├── menu.py           # Menu display
│   └── input_utils.py    # Input validation
└── app.py                # TodoApp controller
```

## Implementation Order

1. **Step 1:** Create project structure and Task model
2. **Step 2:** Implement TaskRepository (in-memory storage)
3. **Step 3:** Implement TaskService (business logic)
4. **Step 4:** Implement UI utilities (input validation)
5. **Step 5:** Implement menu display functions
6. **Step 6:** Implement TodoApp controller
7. **Step 7:** Create main.py entry point
8. **Step 8:** Write unit tests
9. **Step 9:** Write integration tests

## Domain Model

### Task Dataclass

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class Task:
    id: int
    description: str
    is_complete: bool = False
```

### Task Validation

```python
def validate_description(description: str) -> str:
    """Validate task description."""
    cleaned = description.strip()
    if not cleaned:
        raise ValueError("Task description cannot be empty.")
    if len(cleaned) > 200:
        raise ValueError("Task description cannot exceed 200 characters.")
    return cleaned
```

## Data Access Layer

### TaskRepository

```python
class TaskRepository:
    def __init__(self):
        self._tasks: list[Task] = []
        self._next_id: int = 1

    def add(self, task: Task) -> Task:
        """Add a task to the repository."""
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
```

## Business Logic Layer

### TaskService

```python
class TaskService:
    def __init__(self, repository: TaskRepository):
        self._repository = repository

    def add_task(self, description: str) -> Task:
        """Add a new task."""
        validated = validate_description(description)
        task = Task(id=0, description=validated)  # ID set by repository
        return self._repository.add(task)

    def get_all_tasks(self) -> list[Task]:
        """Get all tasks."""
        return self._repository.get_all()

    def update_task(self, task_id: int, new_description: str) -> Task:
        """Update a task's description."""
        task = self._repository.get_by_id(task_id)
        if task is None:
            raise ValueError("Task not found.")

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
            raise ValueError("Task not found.")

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

## UI Layer

### Input Validation

```python
def get_int_input(prompt: str, min_val: int, max_val: int) -> int:
    """Get an integer input within a range."""
    while True:
        try:
            value = int(input(prompt).strip())
            if min_val <= value <= max_val:
                return value
            print(f"Error: Please enter a number between {min_val} and {max_val}.")
        except ValueError:
            print("Error: Please enter a valid number.")

def get_optional_string(prompt: str) -> str:
    """Get a string input that can be empty."""
    return input(prompt).strip()

def get_confirmation(prompt: str) -> bool:
    """Get a yes/no confirmation."""
    while True:
        response = input(prompt).strip().lower()
        if response in ('y', 'yes'):
            return True
        if response in ('n', 'no'):
            return False
        print("Error: Please enter 'y' for yes or 'n' for no.")
```

### Menu Display

```python
def display_main_menu() -> None:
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
    print("\n=== MY TASKS ===")
    if not tasks:
        print("No tasks found.")
    else:
        for task in tasks:
            status = "[x]" if task.is_complete else "[ ]"
            print(f"[#{task.id}] {status} {task.description}")
    print(f"\nTotal tasks: {len(tasks)}")

def display_success(message: str) -> None:
    print(f"\n{message}")

def display_error(message: str) -> None:
    print(f"\nError: {message}")
```

## Application Controller

### TodoApp

```python
class TodoApp:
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
        description = input("Enter task description: ").strip()
        try:
            task = self._service.add_task(description)
            display_success(f"Task #{task.id} added.")
        except ValueError as e:
            display_error(str(e))

    def _handle_view(self) -> None:
        tasks = self._service.get_all_tasks()
        display_tasks(tasks)

    def _handle_update(self) -> None:
        if self._service.count() == 0:
            display_error("No tasks available. Add a task first.")
            return

        task_id = get_int_input("Enter task number to update: ", 1, 999)
        new_description = input(
            "Enter new description (or press Enter to keep current): "
        ).strip()

        try:
            task = self._service.update_task(task_id, new_description)
            display_success(f"Task #{task.id} updated.")
        except ValueError as e:
            display_error(str(e))

    def _handle_delete(self) -> None:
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
        self._running = False
```

## Entry Point

### main.py

```python
from app import TodoApp

def main() -> None:
    app = TodoApp()
    app.run()

if __name__ == "__main__":
    main()
```

## Testing Strategy

### Unit Tests

| Component | Test Cases |
|-----------|------------|
| Task | Creation with all fields, default values |
| TaskRepository | Add, get, update, delete, count |
| TaskService | All operations, error cases |
| Input Validation | Valid/invalid inputs, edge cases |

### Integration Tests

| Scenario | Expected Result |
|----------|-----------------|
| Full add → view → update → toggle → delete flow |
| Add multiple tasks and verify list |
| Update with empty description (no change) |
| Delete with cancellation |
| Toggle completion status |

### Test Coverage Target
- Unit: >90%
- Integration: >80%
- Overall: >85%

## Error Handling

### Exception Hierarchy

```python
class TaskError(Exception):
    """Base exception for task operations."""
    pass

class TaskNotFoundError(TaskError):
    """Raised when a task is not found."""
    pass

class ValidationError(TaskError):
    """Raised when validation fails."""
    pass
```

## Risk Analysis

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Invalid input crash | Low | Medium | Try/except around all input |
| Infinite loop | Low | Low | Fixed range validation |
| Memory exhaustion | Low | Low | List size limits (<1000 tasks) |

## Definition of Done

- [ ] Project structure created
- [ ] Task model defined
- [ ] TaskRepository implements in-memory storage
- [ ] TaskService implements business logic
- [ ] UI utilities handle all input scenarios
- [ ] TodoApp controller manages lifecycle
- [ ] Main entry point works
- [ ] Unit tests pass with >90% coverage
- [ ] Integration tests pass
- [ ] No external dependencies
- [ ] Application runs without errors
