"""Todo Application - Entry Point."""

import argparse
import sys
from datetime import datetime, timedelta, timezone

from app.application import TodoApplication
from app.storage.memory_storage import MemoryStorage
from app.models.task import TodoTask
from app.models.task_status import TaskStatus, TaskPriority


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Todo Application")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run with sample data"
    )
    return parser.parse_args()


def load_demo_data(storage: MemoryStorage) -> None:
    """Load demo data for testing."""
    demo_tasks = [
        TodoTask(
            title="Learn Python",
            description="Complete Python tutorial exercises",
            priority=TaskPriority.HIGH,
            category="Education",
            due_date=datetime.now(timezone.utc) + timedelta(days=7)
        ),
        TodoTask(
            title="Buy groceries",
            description="Milk, Bread, Eggs",
            priority=TaskPriority.MEDIUM,
            category="Personal",
            status=TaskStatus.COMPLETED
        ),
        TodoTask(
            title="Prepare presentation",
            priority=TaskPriority.URGENT,
            category="Work",
            due_date=datetime.now(timezone.utc) + timedelta(days=1)
        ),
    ]

    for task in demo_tasks:
        storage.create(task)

    print(f"\nLoaded {len(demo_tasks)} demo tasks.")


def main():
    """Main entry point for the application."""
    args = parse_arguments()

    print("========================================")
    print("       Welcome to Todo App!")
    print("========================================")

    app = TodoApplication()

    if args.demo:
        load_demo_data(app.storage)

    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\nShutting down gracefully...")
    finally:
        print("Thank you for using Todo App. Goodbye!")


if __name__ == "__main__":
    main()
