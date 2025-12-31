"""Todo List Console Application.

A simple in-memory task manager that allows users to:
- Add tasks
- View tasks
- Update tasks
- Delete tasks
- Toggle task completion status
"""

from todo_console.app import TodoApp


def main() -> None:
    """Main entry point for the application."""
    app = TodoApp()
    app.run()


if __name__ == "__main__":
    main()
