from todo_console.models.task import Task


def display_main_menu() -> None:
    """Display the main menu."""
    print(
        """
=== TODO LIST ===
1. Add Task
2. View Tasks
3. Update Task
4. Delete Task
5. Toggle Complete
6. Exit

Enter your choice (1-6):
""".strip()
    )


def display_tasks(tasks: list[Task]) -> None:
    """Display all tasks in a formatted list."""
    print("\n=== MY TASKS ===")
    if not tasks:
        print("No tasks found.")
    else:
        for task in tasks:
            status = "[x]" if task.is_complete else "[ ]"
            print(f"[#{task.id}] {status} {task.description}")
    print(f"\nTotal tasks: {len(tasks)}")


def display_success(message: str) -> None:
    """Display a success message."""
    print(f"\n{message}")


def display_error(message: str) -> None:
    """Display an error message."""
    print(f"\nError: {message}")


def display_header(title: str) -> None:
    """Display a section header."""
    print(f"\n{title}")


def display_divider() -> None:
    """Display a divider line."""
    print("-" * 40)


def display_task_number_prompt() -> None:
    """Display prompt for task number input."""
    print()


def display_task_updated(task: Task) -> None:
    """Display confirmation of task update."""
    print(f"\nTask #{task.id} updated.")


def display_task_added(task: Task) -> None:
    """Display confirmation of task addition."""
    print(f"\nTask #{task.id} added.")


def display_task_deleted() -> None:
    """Display confirmation of task deletion."""
    print("\nTask deleted.")


def display_task_status(task: Task) -> None:
    """Display task status change."""
    status = "Complete" if task.is_complete else "Incomplete"
    print(f"\nTask #{task.id} marked as {status}.")
