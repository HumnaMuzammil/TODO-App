from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from app.models.task import TodoTask


class MemoryStorage:
    """In-memory storage for tasks."""

    def __init__(self):
        self._tasks: dict[UUID, TodoTask] = {}

    def create(self, task: TodoTask) -> TodoTask:
        """Create a new task in storage."""
        self._tasks[task.id] = task
        return task

    def get_by_id(self, task_id: UUID) -> Optional[TodoTask]:
        """Retrieve a task by its ID."""
        return self._tasks.get(task_id)

    def get_all(self) -> list[TodoTask]:
        """Retrieve all tasks."""
        return list(self._tasks.values())

    def update(self, task: TodoTask) -> TodoTask:
        """Update an existing task."""
        task.updated_at = datetime.now(timezone.utc)
        self._tasks[task.id] = task
        return task

    def delete(self, task_id: UUID) -> bool:
        """Delete a task by its ID."""
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def count(self) -> int:
        """Return the count of all tasks."""
        return len(self._tasks)

    def clear(self) -> None:
        """Clear all tasks (for testing)."""
        self._tasks.clear()
