# Todo CRUD Specification

**Feature:** Todo Task Management
**Phase:** I - Foundation
**Status:** Draft
**Version:** 1.0

## Overview

This specification defines the todo task management functionality for the Evolution of Todo system. Users can create, read, update, and delete todo tasks with a structured data model supporting priorities, categories, due dates, and completion tracking.

## Functional Requirements

### REQ-1: Create Todo Task

**Given** a user wants to create a new todo task
**When** the user provides task information (title, optional description, optional due date, optional priority, optional category)
**Then** the system creates a new task with:
- Auto-generated unique identifier (UUID)
- Title (required, 1-200 characters)
- Description (optional, max 5000 characters)
- Status: PENDING (default), IN_PROGRESS, COMPLETED
- Priority: LOW (default), MEDIUM, HIGH, URGENT
- Category (optional, user-defined or system-suggested)
- Due date (optional)
- Created timestamp (auto-generated)
- Updated timestamp (auto-generated)

**Acceptance Criteria:**
- [ ] Task is persisted to database
- [ ] Response includes full task details
- [ ] Created timestamp is UTC at time of creation
- [ ] Duplicate titles are allowed (user may have multiple tasks with same title)

### REQ-2: Read Single Todo Task

**Given** a user wants to view a specific todo task
**When** the user provides a valid task identifier
**Then** the system returns the complete task record including:
- All fields from REQ-1
- Any AI-generated metadata (classification, suggestions)

**Acceptance Criteria:**
- [ ] Task is returned if it exists
- [ ] 404 response if task does not exist
- [ ] Response includes all fields (no hidden data)

### REQ-3: List Todo Tasks

**Given** a user wants to view all their todo tasks
**When** the user requests the task list
**Then** the system returns a paginated list of tasks with optional filtering

**Query Parameters:**
- `status` (optional): Filter by status (PENDING, IN_PROGRESS, COMPLETED)
- `priority` (optional): Filter by priority (LOW, MEDIUM, HIGH, URGENT)
- `category` (optional): Filter by category name
- `page` (optional, default: 1): Page number
- `page_size` (optional, default: 20, max: 100): Items per page
- `sort_by` (optional, default: created_at): Sort field (created_at, due_date, priority, title)
- `sort_order` (optional, default: desc): Sort order (asc, desc)

**Acceptance Criteria:**
- [ ] Returns paginated results with metadata (total, page, page_size, total_pages)
- [ ] Applies all specified filters
- [ ] Default sort is created_at descending (newest first)
- [ ] Empty list returned if no tasks match filters

### REQ-4: Update Todo Task

**Given** a user wants to modify an existing todo task
**When** the user provides a valid task identifier and updated fields
**Then** the system updates only the provided fields

**Updatable Fields:**
- Title (1-200 characters)
- Description (max 5000 characters)
- Status (PENDING, IN_PROGRESS, COMPLETED)
- Priority (LOW, MEDIUM, HIGH, URGENT)
- Category (string or null)
- Due date (datetime or null)

**Acceptance Criteria:**
- [ ] Only specified fields are modified
- [ ] Updated timestamp changes to current time
- [ ] Unchanged fields remain as before
- [ ] 404 response if task does not exist
- [ ] Validation errors returned for invalid field values

### REQ-5: Delete Todo Task

**Given** a user wants to remove a todo task
**When** the user provides a valid task identifier
**Then** the task is permanently removed from the database

**Acceptance Criteria:**
- [ ] Task is deleted (not soft-deleted)
- [ ] 404 response if task does not exist
- [ ] 204 response on successful deletion (no body)

### REQ-6: Bulk Operations

**Given** a user wants to perform operations on multiple tasks
**When** the user provides a list of task identifiers
**Then** the system supports:
- Bulk status update
- Bulk priority update
- Bulk delete

**Acceptance Criteria:**
- [ ] Bulk update modifies all specified tasks atomically
- [ ] Returns list of successfully updated task IDs
- [ ] Returns list of failed task IDs with reasons
- [ ] Partial success is allowed and documented

## Data Model

### TodoTask Entity

```python
class TodoTask:
    id: UUID                    # Primary key, auto-generated
    title: str                  # Required, 1-200 chars
    description: str | None     # Optional, max 5000 chars
    status: TaskStatus          # Enum: PENDING, IN_PROGRESS, COMPLETED
    priority: TaskPriority      # Enum: LOW, MEDIUM, HIGH, URGENT
    category: str | None        # Optional category name
    due_date: datetime | None   # Optional due date
    created_at: datetime        # Auto-generated UTC
    updated_at: datetime        # Auto-generated on update
    user_id: UUID               # Owner identifier
```

### Enums

```python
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

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/v1/tasks | Create a new task |
| GET | /api/v1/tasks/{id} | Get a single task |
| GET | /api/v1/tasks | List tasks with filtering/pagination |
| PUT | /api/v1/tasks/{id} | Update a task |
| DELETE | /api/v1/tasks/{id} | Delete a task |
| POST | /api/v1/tasks/bulk/status | Bulk status update |
| POST | /api/v1/tasks/bulk/priority | Bulk priority update |
| DELETE | /api/v1/tasks/bulk | Bulk delete |

## Error Responses

| Status Code | Error Type | Description |
|-------------|------------|-------------|
| 400 | validation_error | Invalid input data |
| 404 | not_found | Task not found |
| 422 | validation_error | Unprocessable entity |
| 500 | internal_error | Server error |

## Non-Functional Requirements

### Performance
- List endpoint: < 200ms p95 response time
- Single CRUD operations: < 100ms p95 response time
- Support up to 10,000 tasks per user

### Security
- All endpoints require authentication
- Users can only access their own tasks (user_id based isolation)
- Input sanitization for all string fields

### Reliability
- 99.9% availability target
- Idempotent create/update operations
