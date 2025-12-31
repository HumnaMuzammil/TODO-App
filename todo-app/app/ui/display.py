from typing import Optional
from datetime import datetime

from app.models.task import TodoTask
from app.models.task_status import TaskStatus


def format_task_for_display(task: TodoTask) -> str:
    """Format a task for display."""
    status_icon = "[x]" if task.status == TaskStatus.COMPLETED else "[ ]"
    due_date_str = task.due_date.strftime("%Y-%m-%d") if task.due_date else "None"
    desc_str = f"\n  Description: {task.description}" if task.description else ""

    return (
        f"{status_icon} [{task.priority.value}] {task.title}\n"
        f"  ID: {task.id}\n"
        f"  Status: {task.status.value}\n"
        f"  Priority: {task.priority.value}\n"
        f"  Category: {task.category or 'None'}\n"
        f"  Due Date: {due_date_str}\n"
        f"  Created: {task.created_at.strftime('%Y-%m-%d %H:%M')}\n"
        f"  Updated: {task.updated_at.strftime('%Y-%m-%d %H:%M')}"
        f"{desc_str}"
    )


def display_task_list(tasks: list[TodoTask]) -> None:
    """Display a list of tasks."""
    if not tasks:
        print("\nNo tasks found. Add some tasks to get started!")
        return

    print(f"\n=== Tasks ({len(tasks)} total) ===\n")
    for i, task in enumerate(tasks, 1):
        print(f"{i}. {format_task_for_display(task)}")
        print()


def display_single_task(task: TodoTask) -> None:
    """Display a single task."""
    print(f"\n{format_task_for_display(task)}")
