from typing import Optional
from todo_console.models.task import Task
from todo_console.repositories.task_repository import TaskRepository
from todo_console.repositories.validation import validate_description


class TaskService:
    """Business logic for task operations."""

    def __init__(self, repository: TaskRepository):
        self._repository = repository

    def add_task(self, description: str) -> Task:
        """Add a new task."""
        validated = validate_description(description)
        task = Task(id=0, description=validated)
        return self._repository.add(task)

    def get_all_tasks(self) -> list[Task]:
        """Get all tasks."""
        return self._repository.get_all()

    def update_task(self, task_id: int, new_description: str) -> Task:
        """Update a task's description."""
        task = self._repository.get_by_id(task_id)
        if task is None:
            raise ValueError("Task not found. Please enter a valid task number.")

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
            raise ValueError("Task not found. Please enter a valid task number.")

        task.is_complete = not task.is_complete
        self._repository.update(task)
        return task

    def get_task(self, task_id: int) -> Optional[Task]:
        """Get a single task by ID."""
        return self._repository.get_by_id(task_id)

    def count(self) -> int:
        """Return the total number of tasks."""
        return self._repository.count()
