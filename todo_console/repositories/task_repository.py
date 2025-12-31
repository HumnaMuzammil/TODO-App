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
