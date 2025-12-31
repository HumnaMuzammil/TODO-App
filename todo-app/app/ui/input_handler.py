from typing import Optional

from app.ui.menu import MenuOption


def get_user_choice() -> MenuOption:
    """Get and validate user menu choice."""
    while True:
        choice = input("Enter your choice (1-7): ").strip()
        if choice in [opt.value for opt in MenuOption]:
            return MenuOption(choice)
        print("Invalid choice. Please enter 1-7.")
