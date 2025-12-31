# Phase I Console Application Specification

**Feature:** Todo Management Console Application
**Phase:** I - Foundation (Console)
**Status:** Draft
**Version:** 1.0
**Parent Constitution:** /c/Users/kk/Desktop/bonsai/sp.constitution

## Overview

This specification defines Phase I of the "Evolution of Todo" project: a simple in-memory console application for task management. This phase establishes the foundational task management concept without external dependencies, database persistence, or network concepts.

## Scope

### In Scope (Phase I Console)

- In-memory task storage (data lost on exit)
- Menu-driven CLI interaction
- Single user (no authentication)
- Five core features: Add, View, Update, Delete, Toggle Complete

### Out of Scope (Phase I Console)

- Any database or file persistence
- Authentication or user accounts
- Web API or network concepts
- AI classification
- Bulk operations
- Filtering or search
- Sorting options
- Categories or priorities
- Due dates
- Subtasks
- Any Phase II+ features

## User Stories

### US-1: Add Task

**As a** user
**I want to** add a new task to my list
**So that** I can track things I need to do

**Scenario: Add a task successfully**
```
Given I have started the application
When I choose to add a task
And I enter "Buy groceries"
Then the system confirms the task was added
And the task appears in my list with status "Incomplete"
```

**Scenario: Add an empty task**
```
Given I have started the application
When I choose to add a task
And I enter an empty string or only whitespace
Then the system shows an error message
And the task is not added
```

### US-2: View Task List

**As a** user
**I want to** see all my tasks
**So that** I can review what I need to do

**Scenario: View tasks when list is empty**
```
Given I have no tasks
When I choose to view my list
Then the system shows "No tasks found"
```

**Scenario: View tasks with items**
```
Given I have added "Buy groceries" and "Walk the dog"
When I choose to view my list
Then I see both tasks displayed
And each task shows its number, description, and status
```

### US-3: Update Task

**As a** user
**I want to** edit an existing task
**So that** I can correct or improve task descriptions

**Scenario: Update a task successfully**
```
Given I have added "Buy groceris" (misspelled)
When I choose to update task #1
And I enter "Buy groceries"
Then the task description is changed to "Buy groceries"
And the status remains "Incomplete"
```

**Scenario: Update a non-existent task**
```
Given I have 2 tasks
When I try to update task #5
Then the system shows "Task not found"
And no tasks are modified
```

**Scenario: Update with empty description**
```
Given I have added "Buy groceries"
When I try to update task #1 with empty input
Then the system shows an error message
And the original task description is unchanged
```

### US-4: Delete Task

**As a** user
**I want to** remove a task from my list
**So that** I can get rid of completed or unwanted tasks

**Scenario: Delete a task successfully**
```
Given I have added "Buy groceries"
When I choose to delete task #1
And I confirm the deletion
Then the task is removed from the list
And the remaining tasks keep their original numbers
```

**Scenario: Delete a non-existent task**
```
Given I have 2 tasks
When I try to delete task #5
Then the system shows "Task not found"
And no tasks are deleted
```

**Scenario: Delete with cancellation**
```
Given I have added "Buy groceries"
When I choose to delete task #1
But I decline the confirmation
Then the task is not deleted
And the task remains in the list
```

### US-5: Mark Task Complete / Incomplete

**As a** user
**I want to** toggle a task's completion status
**So that** I can track what I've done and what remains

**Scenario: Mark task as complete**
```
Given I have added "Buy groceries" with status "Incomplete"
When I mark task #1 as complete
Then the task status changes to "Complete"
And it is visually distinguished from incomplete tasks
```

**Scenario: Mark task as incomplete**
```
Given I have marked "Buy groceries" as complete
When I mark task #1 as incomplete
Then the task status changes to "Incomplete"
```

**Scenario: Toggle a non-existent task**
```
Given I have 2 tasks
When I try to toggle task #5
Then the system shows "Task not found"
And no tasks are modified
```

## Data Model

### Task Entity

```python
class Task:
    id: int              # 1-based sequential identifier
    description: str     # Task text (1-200 characters)
    is_complete: bool    # False for incomplete, True for complete
```

### Task Model Constraints

| Field | Type | Constraint | Description |
|-------|------|------------|-------------|
| id | int | 1 to N, sequential | Auto-assigned on creation, never changes |
| description | str | Required, 1-200 chars | User-provided task text |
| is_complete | bool | Required | Default False (incomplete) |

### In-Memory Storage

```python
tasks: list[Task] = []
next_task_id: int = 1
```

## CLI Interaction Flow

### Main Menu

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

### Add Task Flow

```
Enter task description: [user input]
```

### View Tasks Flow

```
=== MY TASKS ===
[#1] [ ] Buy groceries
[#2] [x] Walk the dog (Complete)
[#3] [ ] Pay bills

Total tasks: 3
```

### Update Task Flow

```
Enter task number to update: [user input]
Enter new description (or press Enter to keep current): [user input]
```

### Delete Task Flow

```
Enter task number to delete: [user input]
Are you sure you want to delete this task? (y/n): [user input]
```

### Toggle Complete Flow

```
Enter task number to toggle: [user input]
```

## Acceptance Criteria

### AC-1: Add Task

- [ ] Input accepts non-empty string (1-200 characters)
- [ ] Empty or whitespace-only input rejected with error message
- [ ] Task assigned unique sequential ID starting at 1
- [ ] New task defaults to incomplete status
- [ ] System confirms task was added
- [ ] New task appears in view with correct status

### AC-2: View Tasks

- [ ] Empty list displays "No tasks found"
- [ ] Tasks displayed with ID number, status indicator, and description
- [ ] Incomplete tasks show `[ ]` indicator
- [ ] Complete tasks show `[x]` indicator
- [ ] Total task count displayed
- [ ] Tasks shown in creation order (FIFO)

### AC-3: Update Task

- [ ] Valid task ID allows description edit
- [ ] Empty new description keeps original (no change)
- [ ] Non-empty new description replaces original
- [ ] Invalid task ID shows error
- [ ] Status unchanged by update operation
- [ ] Only the specified task is modified

### AC-4: Delete Task

- [ ] Valid task ID prompts for confirmation
- [ ] Confirmation with 'y' deletes the task
- [ ] Confirmation with 'n' cancels deletion
- [ ] Invalid task ID shows error
- [ ] Task removed from in-memory list
- [ ] Remaining tasks retain their IDs (no renumbering)

### AC-5: Toggle Complete

- [ ] Valid task ID switches completion status
- [ ] Incomplete becomes complete
- [ ] Complete becomes incomplete
- [ ] Invalid task ID shows error
- [ ] Task description unchanged
- [ ] System confirms the status change

## Error Cases

### EC-1: Invalid Task ID

**Condition:** User references a task number that does not exist

**Response:**
```
Error: Task not found. Please enter a valid task number.
```

**Affected Operations:** Update, Delete, Toggle Complete

### EC-2: Empty Task List

**Condition:** User attempts to view, update, delete, or toggle when no tasks exist

**Response for View:**
```
=== MY TASKS ===
No tasks found.

Total tasks: 0
```

**Response for Update/Delete/Toggle:**
```
Error: No tasks available. Add a task first.
```

### EC-3: Empty Input

**Condition:** User enters empty or whitespace-only input for task description

**Response:**
```
Error: Task description cannot be empty. Please enter a task description.
```

**Affected Operations:** Add Task, Update Task

### EC-4: Invalid Menu Choice

**Condition:** User enters a number outside the valid menu range

**Response:**
```
Error: Invalid choice. Please enter a number between 1 and 6.
```

### EC-5: Invalid Confirmation

**Condition:** User enters anything other than 'y' or 'n' for delete confirmation

**Response:**
```
Error: Please enter 'y' for yes or 'n' for no.
```

## Non-Functional Requirements

### Performance
- All operations complete in < 100ms
- List view handles up to 1000 tasks without degradation

### Usability
- Clear, readable output formatting
- Consistent error messages
- Visual distinction between complete and incomplete tasks

### Reliability
- No crashes on invalid input
- Graceful handling of all error conditions
- Application can be restarted without data loss concerns (no persistence)

### Constraints
- Pure Python (no external dependencies)
- No file I/O
- No network operations
- No database connections
- Single-user, single-session

## Application Lifecycle

### Startup

```
=== TODO LIST APPLICATION ===
Type 'help' for commands or 'exit' to quit.

Main Menu:
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Toggle Complete
6. Exit

Enter your choice (1-6):
```

### Runtime

- User enters menu number (1-6)
- Application executes selected operation
- Application returns to main menu after operation

### Shutdown

```
Goodbye!
```

## Definition of Done

- [ ] All 5 features (Add, View, Update, Delete, Toggle) implemented
- [ ] All acceptance criteria verified
- [ ] All error cases handled gracefully
- [ ] In-memory storage works correctly during session
- [ ] Application exits cleanly
- [ ] No external dependencies required
- [ ] Code follows clean architecture principles
- [ ] Code is readable and maintainable

## References

- **Parent Constitution:** `/c/Users/kk/Desktop/bonsai/sp.constitution`
- **Phase Scope:** Foundation - Console-only, no persistence
- **Technology:** Python (standard library only)
