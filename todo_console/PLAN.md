# Phase I Console Application - Technical Plan

**Based on:** specs/phase-i-console/spec.md
**Status:** Draft
**Version:** 1.0

## Overview

This document describes HOW the approved Phase I specification will be implemented. It is derived strictly from the specification and global constitution, without introducing new features or capabilities beyond the defined requirements.

## 1. High-Level Application Structure

### Single Python Program

The application is implemented as a single Python module (`todo.py`) that contains all functionality. This satisfies the constraint of no external dependencies and simplifies distribution.

```
todo.py
├── Task class              # Data model
├── TaskList class          # Data management
├── TodoApp class           # Application controller
└── main() function         # Entry point
```

### Program Organization

```
+------------------+
|   main()         |  Entry point, creates TodoApp, calls run()
+------------------+
         |
         v
+------------------+
|   TodoApp        |  Manages CLI loop, user input, dispatches operations
+------------------+
         |
         v
+------------------+
|   TaskList       |  Manages in-memory task storage, CRUD operations
+------------------+
         |
         v
+------------------+
|   Task           |  Data structure representing a single task
+------------------+
```

### No External Dependencies

- Only Python standard library modules are used:
  - `dataclasses` for the Task class
  - No file I/O, database connections, or network operations
  - No third-party packages required

## 2. In-Memory Data Structures

### Task Class (Data Model)

```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class Task:
    id: int              # 1-based sequential identifier
    description: str     # Task text (1-200 characters)
    is_complete: bool    # False=incomplete, True=complete
```

**Constraints from specification:**
- `id`: Integer, 1-based, sequential, never changes after assignment
- `description`: String, required, 1-200 characters, user-provided
- `is_complete`: Boolean, defaults to False (incomplete)

### TaskList Class (In-Memory Storage)

```python
class TaskList:
    def __init__(self):
        self._tasks: list[Task] = []      # In-memory task list
        self._next_id: int = 1            # Next available ID

    def add(self, description: str) -> Task
    def get_all(self) -> list[Task]
    def get_by_id(self, task_id: int) -> Optional[Task]
    def update(self, task_id: int, new_description: str) -> Task
    def delete(self, task_id: int) -> bool
    def toggle(self, task_id: int) -> Task
    def count(self) -> int
```

**In-memory storage:**
- Tasks stored in a Python `list[Task]`
- Data persists only during program execution
- Data is lost when the program exits (per specification)
- No file-based or database persistence

## 3. Task Identification Strategy

### Sequential ID Generation

**Strategy:** Simple 1-based sequential counter.

```python
class TaskList:
    def __init__(self):
        self._tasks: list[Task] = []
        self._next_id: int = 1

    def add(self, description: str) -> Task:
        task = Task(
            id=self._next_id,
            description=description,
            is_complete=False
        )
        self._tasks.append(task)
        self._next_id += 1
        return task
```

**ID Assignment Rules:**
1. First task created gets ID = 1
2. Each subsequent task gets next sequential ID
3. ID is assigned at creation time and never changes
4. Deleting a task does NOT reassign IDs
5. Deleted task IDs are NOT reused

**Example:**
```
Add "Buy groceries"     -> ID = 1
Add "Walk the dog"      -> ID = 2
Add "Pay bills"         -> ID = 3
Delete task #2          -> Tasks #1 and #3 remain
Add "Call mom"          -> ID = 4 (not 2)
```

This satisfies the specification requirement: "remaining tasks keep their original numbers"

## 4. CLI Control Flow

### Main Menu Loop

```python
class TodoApp:
    def run(self) -> None:
        print("=== TODO LIST APPLICATION ===")
        print("Type 'help' for commands or 'exit' to quit.\n")

        while True:
            self._display_menu()
            choice = self._get_menu_choice()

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
                print("\nGoodbye!")
                break
```

### Menu Display

```
=== TODO LIST ===
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Toggle Complete
6. Exit

Enter your choice (1-6):
```

### User Input Handling

```python
def _get_menu_choice(self) -> int:
    while True:
        try:
            choice = int(input("Enter your choice (1-6): ").strip())
            if 1 <= choice <= 6:
                return choice
            print("Error: Invalid choice. Please enter a number between 1 and 6.")
        except ValueError:
            print("Error: Please enter a valid number.")
```

### Operation Flows

#### Add Task
```
1. Display prompt: "Enter task description: "
2. Get user input
3. Validate input (not empty, <= 200 chars)
4. Create task with new ID
5. Display: "Task #<id> added."
```

#### View Tasks
```
1. Check if tasks exist
2. If empty: display "No tasks found."
3. If not empty: display each task
   Format: "[#<id>] [<status>] <description>"
   Status: [ ] for incomplete, [x] for complete
4. Display: "Total tasks: <count>"
```

#### Update Task
```
1. Check if tasks exist (error if empty)
2. Prompt: "Enter task number to update: "
3. Get and validate task ID
4. If task not found: display error
5. Prompt: "Enter new description (or press Enter to keep current): "
6. If new description is empty: keep original
7. If new description provided: validate and update
8. Display: "Task #<id> updated."
```

#### Delete Task
```
1. Check if tasks exist (error if empty)
2. Prompt: "Enter task number to delete: "
3. Get and validate task ID
4. If task not found: display error
5. Prompt: "Are you sure you want to delete this task? (y/n): "
6. If 'y' or 'yes': delete task, display "Task deleted."
7. If 'n' or 'no': cancel, display nothing
8. If invalid input: reprompt
```

#### Toggle Complete
```
1. Check if tasks exist (error if empty)
2. Prompt: "Enter task number to toggle: "
3. Get and validate task ID
4. If task not found: display error
5. Toggle is_complete status
6. Display: "Task #<id> marked as <Complete/Incomplete>."
```

## 5. Separation of Responsibilities

### Clean Architecture Layers

```
┌──────────────────────────────────────────────────────────────┐
│                    Presentation Layer                         │
│  (TodoApp class - CLI interaction, user input/output)        │
├──────────────────────────────────────────────────────────────┤
│                     Business Logic                            │
│  (TaskList class - task operations, validation rules)        │
├──────────────────────────────────────────────────────────────┤
│                       Data Model                              │
│  (Task class - pure data structure)                          │
└──────────────────────────────────────────────────────────────┘
```

### Task Class (Data Model)

**Responsibility:** Store task data only
- Has no knowledge of the task list or CLI
- Pure data container with validation in `__post_init__`
- No business logic or I/O operations

### TaskList Class (Business Logic)

**Responsibility:** Manage task data and operations
- CRUD operations on tasks
- ID generation and assignment
- Validation of task descriptions
- No knowledge of CLI or user interaction
- Returns data to caller

### TodoApp Class (Presentation)

**Responsibility:** Handle CLI interaction
- Display menus and prompts
- Get user input
- Call TaskList operations
- Display results and errors
- Manage application lifecycle (loop, exit)

### Communication Flow

```
User Input → TodoApp (presentation)
          → TaskList (business logic)
          → Task (data model)

Task (data) → TaskList (business logic)
           → TodoApp (presentation)
           → User Output
```

**Example: Add Task**
```
1. TodoApp: Display "Enter task description: "
2. TodoApp: Get user input "Buy groceries"
3. TodoApp: Call task_list.add("Buy groceries")
4. TaskList: Create Task(id=1, description="Buy groceries", is_complete=False)
5. TaskList: Return Task object
6. TodoApp: Display "Task #1 added."
```

## 6. Error Handling Strategy

### Error Types and Responses

| Error Type | Condition | Response |
|------------|-----------|----------|
| Invalid menu choice | Input not 1-6 | "Error: Invalid choice. Please enter a number between 1 and 6." |
| Empty task description | Input is empty or whitespace | "Error: Task description cannot be empty. Please enter a task description." |
| Task description too long | Input > 200 chars | "Error: Task description cannot exceed 200 characters." |
| Task not found | Invalid task ID referenced | "Error: Task not found. Please enter a valid task number." |
| No tasks exist | Operation requires tasks but none exist | "Error: No tasks available. Add a task first." |
| Invalid confirmation | Input not 'y' or 'n' for delete | "Error: Please enter 'y' for yes or 'n' for no." |

### Error Handling Implementation

```python
class TaskList:
    def get_by_id(self, task_id: int) -> Optional[Task]:
        for task in self._tasks:
            if task.id == task_id:
                return task
        return None  # Caller handles "not found"

    def add(self, description: str) -> Task:
        description = description.strip()
        if not description:
            raise ValueError("Task description cannot be empty.")
        if len(description) > 200:
            raise ValueError("Task description cannot exceed 200 characters.")
        # ... create task
```

```python
class TodoApp:
    def _handle_delete(self) -> None:
        if self._task_list.count() == 0:
            print("Error: No tasks available. Add a task first.")
            return

        task_id = self._get_task_id_input()
        task = self._task_list.get_by_id(task_id)
        if task is None:
            print("Error: Task not found. Please enter a valid task number.")
            return

        if self._get_confirmation():
            self._task_list.delete(task_id)
            print("Task deleted.")
```

### Graceful Degradation

- All invalid inputs are handled with informative error messages
- No crashes on TypeError or ValueError
- Application continues running after errors
- User can retry after seeing error message

## 7. Implementation Summary

### File Structure

```
todo.py/
├── if __name__ == "__main__":  # Entry point
├── class Task                   # Data model
├── class TaskList              # Business logic + storage
└── class TodoApp               # CLI controller
```

### No Prohibited Features

| Prohibited Item | Implementation Approach |
|-----------------|------------------------|
| Databases | In-memory Python list only |
| File storage | No file I/O operations |
| Web frameworks | Pure console input/output |
| External services | No network operations |
| Future phase concepts | Only Phase I features implemented |

### Compliance with Constitution

- **Spec-Driven Development:** All implementation follows the specification
- **No Feature Invention:** Only approved Phase I features implemented
- **No Deviation:** Implementation matches specification exactly
- **Clean Architecture:** Separation of concerns maintained
- **Quality Principles:** Readable, maintainable, testable code

## 8. Testability

### Unit Test Targets

| Component | What to Test |
|-----------|-------------|
| Task | Field validation, default values |
| TaskList | All CRUD operations, ID generation, edge cases |
| TodoApp | Menu loop, input validation, error handling |

### Integration Tests

- Full add → view → update → toggle → delete workflow
- Error cases and recovery
- Input validation at each step

## 9. Definition of Done

- [ ] Single Python file structure implemented
- [ ] Task class with validation
- [ ] TaskList class with in-memory storage
- [ ] TodoApp class with CLI loop
- [ ] All 5 operations work (add, view, update, delete, toggle)
- [ ] All error cases handled with proper messages
- [ ] No external dependencies
- [ ] Code is readable and maintainable
- [ ] Tests pass with >80% coverage
