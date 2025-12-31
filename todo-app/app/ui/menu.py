from enum import Enum


class MenuOption(str, Enum):
    """Menu options for the todo application."""
    ADD_TASK = "1"
    VIEW_TASKS = "2"
    UPDATE_TASK = "3"
    DELETE_TASK = "4"
    MARK_COMPLETE = "5"
    MARK_INCOMPLETE = "6"
    EXIT = "7"


def display_main_menu() -> None:
    """Display the main menu."""
    print("\n=== Todo Application ===")
    print("1. Add Task")
    print("2. View Tasks")
    print("3. Update Task")
    print("4. Delete Task")
    print("5. Mark Task Complete")
    print("6. Mark Task Incomplete")
    print("7. Exit")
    print("=======================")
