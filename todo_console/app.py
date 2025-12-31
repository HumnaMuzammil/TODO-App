from todo_console.services.task_service import TaskService
from todo_console.repositories.task_repository import TaskRepository
from todo_console.ui.menu import (
    display_main_menu,
    display_tasks,
    display_success,
    display_error,
)
from todo_console.ui.input_utils import (
    get_int_input,
    get_optional_string,
    get_confirmation,
)


class TodoApp:
    """Main application controller."""

    def __init__(self):
        self._repository = TaskRepository()
        self._service = TaskService(self._repository)
        self._running = False

    def run(self) -> None:
        """Run the application."""
        self._running = True
        print("=== TODO LIST APPLICATION ===")
        print("Type 'help' for commands or 'exit' to quit.\n")

        while self._running:
            display_main_menu()
            choice = get_int_input("Enter your choice (1-6): ", 1, 6)

            if choice == 1:
                self._handle_add()
            elif choice == 2:
                self._handle_view()
            elif choice == 3:
                self._handle_update()
            elif choice == 4:
                self._handle_delete()
            elif choice == 5:
                self._handle_toggle()
            elif choice == 6:
                self._handle_exit()

        print("\nGoodbye!")

    def _handle_add(self) -> None:
        """Handle add task operation."""
        description = input("Enter task description: ").strip()
        try:
            task = self._service.add_task(description)
            display_success(f"Task #{task.id} added.")
        except ValueError as e:
            display_error(str(e))

    def _handle_view(self) -> None:
        """Handle view tasks operation."""
        tasks = self._service.get_all_tasks()
        display_tasks(tasks)

    def _handle_update(self) -> None:
        """Handle update task operation."""
        if self._service.count() == 0:
            display_error("No tasks available. Add a task first.")
            return

        task_id = get_int_input("Enter task number to update: ", 1, 999)
        new_description = get_optional_string(
            "Enter new description (or press Enter to keep current): "
        )

        try:
            task = self._service.update_task(task_id, new_description)
            display_success(f"Task #{task.id} updated.")
        except ValueError as e:
            display_error(str(e))

    def _handle_delete(self) -> None:
        """Handle delete task operation."""
        if self._service.count() == 0:
            display_error("No tasks available. Add a task first.")
            return

        task_id = get_int_input("Enter task number to delete: ", 1, 999)
        if get_confirmation("Are you sure you want to delete this task? (y/n): "):
            if self._service.delete_task(task_id):
                display_success("Task deleted.")
            else:
                display_error("Task not found. Please enter a valid task number.")

    def _handle_toggle(self) -> None:
        """Handle toggle complete operation."""
        if self._service.count() == 0:
            display_error("No tasks available. Add a task first.")
            return

        task_id = get_int_input("Enter task number to toggle: ", 1, 999)
        try:
            task = self._service.toggle_task(task_id)
            status = "Complete" if task.is_complete else "Incomplete"
            display_success(f"Task #{task.id} marked as {status}.")
        except ValueError as e:
            display_error(str(e))

    def _handle_exit(self) -> None:
        """Handle exit operation."""
        self._running = False

    # For testing purposes
    def is_running(self) -> bool:
        return self._running

    # Expose service for testing
    def get_service(self) -> TaskService:
        return self._service
