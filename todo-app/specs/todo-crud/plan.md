# Todo CRUD Implementation Plan

**Based on:** todo-crud/spec.md
**Status:** Draft
**Version:** 1.0

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     Task Routes (FastAPI)                   │
├─────────────────────────────────────────────────────────────┤
│  TaskController                                             │
│  ├── POST /tasks/           → create_task()                │
│  ├── GET /tasks/            → list_tasks()                 │
│  ├── GET /tasks/{id}        → get_task()                   │
│  ├── PUT /tasks/{id}        → update_task()                │
│  ├── DELETE /tasks/{id}     → delete_task()                │
│  ├── POST /tasks/bulk/status→ bulk_update_status()         │
│  ├── POST /tasks/bulk/priority→ bulk_update_priority()     │
│  └── DELETE /tasks/bulk     → bulk_delete()                │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Task Services Layer                      │
├─────────────────────────────────────────────────────────────┤
│  TaskService                                               │
│  ├── create()                                              │
│  ├── get_by_id()                                           │
│  ├── list_with_filters()                                   │
│  ├── update()                                              │
│  ├── delete()                                              │
│  ├── bulk_update_status()                                  │
│  ├── bulk_update_priority()                                │
│  └── bulk_delete()                                         │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                   Task Repository Layer                     │
├─────────────────────────────────────────────────────────────┤
│  TaskRepository                                            │
│  ├── create()                                              │
│  ├── get_by_id()                                           │
│  ├── list()                                                │
│  ├── update()                                              │
│  └── delete()                                              │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Database (Neon DB)                       │
├─────────────────────────────────────────────────────────────┤
│  tables: users, tasks, refresh_tokens                      │
└─────────────────────────────────────────────────────────────┘
```

## Key Decisions

### DEC-1: Soft Delete vs Hard Delete

**Options Considered:**
- Soft delete (is_deleted flag)
- Hard delete (permanent removal)

**Decision:** Hard delete

**Rationale:**
- Specification explicitly states "permanently removed"
- Simpler data model (no need for deleted_at, is_deleted)
- Less storage overhead
- GDPR-friendly (data removal on request)

### DEC-2: Pagination Strategy

**Options Considered:**
- Offset-based pagination
- Cursor-based pagination (keyset)

**Decision:** Offset-based for Phase I

**Rationale:**
- Simpler to implement
- Supports random page access (useful for UI)
- Specification explicitly defines `page` and `page_size`
- Can upgrade to cursor-based in later phases if needed

### DEC-3: Bulk Operation Approach

**Options Considered:**
- Transactional bulk (all-or-nothing)
- Partial success with reporting

**Decision:** Partial success with reporting

**Rationale:**
- Specification requires "partial success is allowed"
- Better user experience (not lose all work on one failure)
- Clear accountability for what succeeded/failed

## Project Structure Addition

```
app/
├── models/
│   ├── task.py              # TodoTask SQLModel definition
│   └── task_status.py       # Status/Priority enums
├── schemas/
│   ├── task_request.py      # CreateTaskRequest, UpdateTaskRequest
│   ├── task_response.py     # TaskResponse, TaskListResponse
│   └── task_query.py        # TaskQueryParams
├── services/
│   └── task_service.py      # Business logic
├── repositories/
│   └── task_repository.py   # Data access
└── routes/
    └── tasks.py             # Task endpoints
```

## Implementation Order

1. **Step 1:** Define SQLModel entities (TodoTask, enums)
2. **Step 2:** Create Pydantic schemas (requests, responses)
3. **Step 3:** Implement TaskRepository (CRUD operations)
4. **Step 4:** Implement TaskService (business logic)
5. **Step 5:** Create Task endpoints (single operations)
6. **Step 6:** Implement filtering and pagination
7. **Step 7:** Implement bulk operations
8. **Step 8:** Add user isolation logic
9. **Step 9:** Write unit tests
10. **Step 10:** Write integration tests

## Database Schema

### Tasks Table (PostgreSQL via SQLModel)

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    priority VARCHAR(20) NOT NULL DEFAULT 'MEDIUM',
    category VARCHAR(100),
    due_date TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(user_id, status);
CREATE INDEX idx_tasks_priority ON tasks(user_id, priority);
CREATE INDEX idx_tasks_category ON tasks(user_id, category);
CREATE INDEX idx_tasks_created_at ON tasks(user_id, created_at DESC);
CREATE INDEX idx_tasks_due_date ON tasks(user_id, due_date);
```

## API Schemas

### CreateTaskRequest

```python
class CreateTaskRequest(BaseModel):
    Title: str = Field(..., min_length=1, max_length=200)
    Description: Optional[str] = Field(None, max_length=5000)
    Status: Optional[TaskStatus] = TaskStatus.PENDING
    Priority: Optional[TaskPriority] = TaskPriority.MEDIUM
    Category: Optional[str] = None
    DueDate: Optional[datetime] = None
```

### UpdateTaskRequest

```python
class UpdateTaskRequest(BaseModel):
    Title: Optional[str] = Field(None, min_length=1, max_length=200)
    Description: Optional[str] = Field(None, max_length=5000)
    Status: Optional[TaskStatus] = None
    Priority: Optional[TaskPriority] = None
    Category: Optional[str] = None
    DueDate: Optional[datetime] = None
    model_config = {"extra": "forbid"}
```

### TaskResponse

```python
class TaskResponse(BaseModel):
    Id: UUID
    Title: str
    Description: Optional[str]
    Status: TaskStatus
    Priority: TaskPriority
    Category: Optional[str]
    DueDate: Optional[datetime]
    CreatedAt: datetime
    UpdatedAt: datetime
    UserId: UUID
    model_config = {"from_attributes": True}
```

### Bulk Operation Responses

```python
class BulkStatusUpdateRequest(BaseModel):
    TaskIds: list[UUID]
    Status: TaskStatus

class BulkPriorityUpdateRequest(BaseModel):
    TaskIds: list[UUID]
    Priority: TaskPriority

class BulkResult(BaseModel):
    Successful: list[UUID]
    Failed: list[TaskOperationResult]
    Total: int

class TaskOperationResult(BaseModel):
    TaskId: UUID
    Error: str
```

## Service Methods

### TaskService Interface

```python
class TaskService:
    async def create(user_id: UUID, data: CreateTaskRequest) -> TaskResponse
    async def get_by_id(task_id: UUID, user_id: UUID) -> TaskResponse
    async def list(
        user_id: UUID,
        filters: TaskQueryParams
    ) -> PaginatedResponse[TaskResponse]
    async def update(
        task_id: UUID,
        user_id: UUID,
        data: UpdateTaskRequest
    ) -> TaskResponse
    async def delete(task_id: UUID, user_id: UUID) -> None
    async def bulk_update_status(
        user_id: UUID,
        task_ids: list[UUID],
        status: TaskStatus
    ) -> BulkResult
    async def bulk_update_priority(
        user_id: UUID,
        task_ids: list[UUID],
        priority: TaskPriority
    ) -> BulkResult
    async def bulk_delete(
        user_id: UUID,
        task_ids: list[UUID]
    ) -> BulkResult
```

## Testing Strategy

### Unit Tests

| Component | Test Cases |
|-----------|------------|
| TaskRepository | Create, read, update, delete, filter |
| TaskService | Business logic, validation, user isolation |
| Schemas | Validation edge cases, boundary values |

### Integration Tests

| Scenario | Expected Result |
|----------|-----------------|
| Create task with all fields | Task persisted, returned with generated fields |
| Create task with minimal fields | Defaults applied correctly |
| Get non-existent task | 404 response |
| List with filters | Only matching tasks returned |
| Pagination | Correct page returned, metadata accurate |
| Update specific fields | Only specified fields changed |
| Delete task | Task removed from database |
| Bulk update mixed existing/non-existing | Success/failure correctly reported |
| Access other user's task | 404 response (user isolation) |

### Test Coverage Target
- Unit: >90%
- Integration: >80%
- Overall: >85%

## Performance Considerations

### Index Strategy
- Composite indexes for common filter combinations
- `user_id` as leading column in all indexes (isolation)
- `created_at` index for default sort

### Query Optimization
- SELECT only required columns for list operations
- Batch database operations for bulk actions
- Connection pooling via SQLModel/Neon

### Limits
- `page_size` max: 100 items
- `page` must be >= 1
- Empty page returns empty list (not error)

## Error Handling

| Error | Condition | Response |
|-------|-----------|----------|
| TaskNotFound | Task doesn't exist or wrong user | 404, not_found |
| ValidationError | Invalid input data | 400, validation_error |
| InvalidUUID | Malformed task ID | 422, validation_error |
| BulkOperationError | All bulk operations fail | 207, multi_status |

## Risk Analysis

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Slow list queries | Medium | Medium | Optimize indexes, limit page_size |
| Data isolation breach | Critical | Low | Always filter by user_id |
| Bulk operation timeout | Medium | Low | Async processing for large batches |
| Race condition on update | Low | Low | Optimistic locking if needed |

## Definition of Done

- [ ] All CRUD endpoints implemented and tested
- [ ] Filtering and pagination work correctly
- [ ] Bulk operations handle partial success
- [ ] User isolation verified (can't access other users' tasks)
- [ ] Response times within SLA (<100ms for single ops)
- [ ] Unit tests pass with >90% coverage
- [ ] Integration tests pass
- [ ] OpenAPI documentation complete
