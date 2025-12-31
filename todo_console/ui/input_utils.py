from typing import Optional


def get_int_input(
    prompt: str,
    min_val: int,
    max_val: int,
    error_message: Optional[str] = None,
) -> int:
    """Get an integer input within a range."""
    if error_message is None:
        error_message = f"Please enter a number between {min_val} and {max_val}."

    while True:
        try:
            value = int(input(prompt).strip())
            if min_val <= value <= max_val:
                return value
            print(f"Error: {error_message}")
        except ValueError:
            print("Error: Please enter a valid number.")


def get_optional_string(prompt: str) -> str:
    """Get a string input that can be empty."""
    return input(prompt).strip()


def get_required_string(
    prompt: str, error_message: Optional[str] = None
) -> str:
    """Get a non-empty string input."""
    if error_message is None:
        error_message = "Input cannot be empty."

    while True:
        value = input(prompt).strip()
        if value:
            return value
        print(f"Error: {error_message}")


def get_confirmation(prompt: str) -> bool:
    """Get a yes/no confirmation."""
    while True:
        response = input(prompt).strip().lower()
        if response in ("y", "yes"):
            return True
        if response in ("n", "no"):
            return False
        print("Error: Please enter 'y' for yes or 'n' for no.")


def clean_task_input(text: str) -> str:
    """Clean and normalize task input."""
    return text.strip()
