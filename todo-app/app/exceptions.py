"""Custom exceptions for the todo application."""


class TodoAppError(Exception):
    """Base exception for todo application errors."""
    pass


class TaskNotFoundError(TodoAppError):
    """Raised when a task is not found."""
    pass


class InvalidInputError(TodoAppError):
    """Raised when user input is invalid."""
    pass


class ValidationError(TodoAppError):
    """Raised when field validation fails."""
    pass
