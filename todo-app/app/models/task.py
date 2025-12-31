from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from app.models.task_status import TaskPriority, TaskStatus


def utc_now() -> datetime:
    """Return current UTC time as timezone-aware datetime."""
    return datetime.now(timezone.utc)


@dataclass
class TodoTask:
    """Task model representing a todo item."""
    title: str
    id: UUID = field(default_factory=uuid4)
    description: Optional[str] = None
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    category: Optional[str] = None
    due_date: Optional[datetime] = None
    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime = field(default_factory=utc_now)

    def __str__(self) -> str:
        """String representation of the task."""
        status_icon = "[x]" if self.status == TaskStatus.COMPLETED else "[ ]"
        return f"{status_icon} {self.title}"
