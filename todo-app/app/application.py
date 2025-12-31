from datetime import datetime
from typing import Optional
from uuid import UUID

from app.models.task import TodoTask
from app.models.task_status import TaskPriority, TaskStatus
from app.storage.memory_storage import MemoryStorage
from app.ui.menu import display_main_menu, MenuOption
from app.ui.input_handler import get_user_choice
from app.ui.display import display_task_list


class TodoApplication:
    """Main application class for the todo CLI."""

    def __init__(self, storage: Optional[MemoryStorage] = None):
        self.storage = storage or MemoryStorage()

    def run(self) -> None:
        """Run the main application loop."""
        while True:
            display_main_menu()
            choice = get_user_choice()

            if choice == MenuOption.ADD_TASK:
                self._handle_add_task()
            elif choice == MenuOption.VIEW_TASKS:
                self._handle_view_tasks()
            elif choice == MenuOption.UPDATE_TASK:
                self._handle_update_task()
            elif choice == MenuOption.DELETE_TASK:
                self._handle_delete_task()
            elif choice == MenuOption.MARK_COMPLETE:
                self._handle_mark_complete()
            elif choice == MenuOption.MARK_INCOMPLETE:
                self._handle_mark_incomplete()
            elif choice == MenuOption.EXIT:
                print("Goodbye!")
                break

    def _handle_add_task(self) -> None:
        """Handle adding a new task."""
        print("\n--- Add New Task ---")

        # Get required title
        title = self._get_non_empty_string("Enter task title: ")

        # Get optional description
        description = self._get_optional_string("Enter description (optional): ")

        # Get optional priority
        priority = self._get_task_priority()

        # Get optional category
        category = self._get_optional_string("Enter category (optional): ")

        # Get optional due date
        due_date = None
        if self._get_yes_no("Do you want to set a due date?"):
            due_date = self._get_date_input()

        # Create and store task
        task = TodoTask(
            title=title,
            description=description,
            priority=priority,
            category=category,
            due_date=due_date
        )

        created = self.storage.create(task)
        print(f"\nTask created successfully! ID: {created.id}")

    def _handle_view_tasks(self) -> None:
        """Handle viewing all tasks."""
        tasks = self.storage.get_all()
        display_task_list(tasks)

    def _handle_update_task(self) -> None:
        """Handle updating an existing task."""
        print("\n--- Update Task ---")

        # Get task by ID
        task_id = self._get_task_id_from_input()
        if not task_id:
            return

        task = self.storage.get_by_id(task_id)
        if not task:
            print(f"Task with ID {task_id} not found.")
            return

        print(f"\nCurrent task: {task.title}")
        print("Leave fields blank to keep current values.")

        # Update title
        new_title = input("Enter new title: ").strip()
        if new_title:
            task.title = new_title

        # Update description
        new_desc = input("Enter new description: ").strip()
        task.description = new_desc if new_desc else None

        # Update priority
        print(f"Current priority: {task.priority.value}")
        if self._get_yes_no("Change priority?"):
            task.priority = self._get_task_priority()

        # Update category
        new_category = input("Enter new category: ").strip()
        task.category = new_category if new_category else None

        # Update due date
        if self._get_yes_no("Change due date?"):
            task.due_date = self._get_date_input()
        elif self._get_yes_no("Remove due date?"):
            task.due_date = None

        # Save updated task
        self.storage.update(task)
        print(f"\nTask updated successfully!")

    def _handle_delete_task(self) -> None:
        """Handle deleting a task."""
        print("\n--- Delete Task ---")

        # Get task by ID
        task_id = self._get_task_id_from_input()
        if not task_id:
            return

        task = self.storage.get_by_id(task_id)
        if not task:
            print(f"Task with ID {task_id} not found.")
            return

        # Show task details and confirm
        print(f"\nTask to delete:")
        print(f"  Title: {task.title}")
        print(f"  Status: {task.status.value}")
        print(f"  Priority: {task.priority.value}")

        if not self._get_yes_no("\nAre you sure you want to delete this task?"):
            print("Delete cancelled.")
            return

        # Delete task
        success = self.storage.delete(task_id)
        if success:
            print(f"\nTask deleted successfully.")
        else:
            print(f"\nFailed to delete task.")

    def _handle_mark_complete(self) -> None:
        """Handle marking a task as complete."""
        print("\n--- Mark Task Complete ---")

        task_id = self._get_task_id_from_input()
        if not task_id:
            return

        task = self.storage.get_by_id(task_id)
        if not task:
            print(f"Task with ID {task_id} not found.")
            return

        task.status = TaskStatus.COMPLETED
        self.storage.update(task)
        print(f"\nTask marked as complete: {task.title}")

    def _handle_mark_incomplete(self) -> None:
        """Handle marking a task as incomplete."""
        print("\n--- Mark Task Incomplete ---")

        task_id = self._get_task_id_from_input()
        if not task_id:
            return

        task = self.storage.get_by_id(task_id)
        if not task:
            print(f"Task with ID {task_id} not found.")
            return

        task.status = TaskStatus.PENDING
        self.storage.update(task)
        print(f"\nTask marked as incomplete: {task.title}")

    # Helper methods for input handling

    def _get_non_empty_string(self, prompt: str) -> str:
        """Get a non-empty string from user input."""
        while True:
            value = input(prompt).strip()
            if value:
                return value
            print("This field is required. Please try again.")

    def _get_optional_string(self, prompt: str) -> str:
        """Get an optional string from user input."""
        return input(prompt).strip() or None

    def _get_task_priority(self) -> TaskPriority:
        """Get task priority from user selection."""
        print("\nSelect Priority:")
        for i, priority in enumerate(TaskPriority, 1):
            print(f"{i}. {priority.value}")
        while True:
            choice = input("Enter choice (1-4, default=2): ").strip()
            if not choice:
                return TaskPriority.MEDIUM
            try:
                idx = int(choice) - 1
                return list(TaskPriority)[idx]
            except (ValueError, IndexError):
                print("Invalid choice. Please enter 1-4.")

    def _get_yes_no(self, prompt: str) -> bool:
        """Get yes/no confirmation from user."""
        while True:
            response = input(f"{prompt} (y/n): ").strip().lower()
            if response in ['y', 'yes']:
                return True
            elif response in ['n', 'no']:
                return False
            print("Please enter 'y' or 'n'.")

    def _get_date_input(self) -> Optional[datetime]:
        """Get a date from user input."""
        print("Enter due date (YYYY-MM-DD): ")
        while True:
            date_str = input().strip()
            try:
                return datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                print("Invalid date format. Please use YYYY-MM-DD.")

    def _get_task_id_from_input(self) -> Optional[UUID]:
        """Get a task ID from user input."""
        task_id_str = input("Enter task ID (or 'c' to cancel): ").strip()
        if task_id_str.lower() == 'c':
            return None
        try:
            return UUID(task_id_str)
        except ValueError:
            print("Invalid UUID format.")
            return None
