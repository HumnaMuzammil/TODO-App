from dataclasses import dataclass
from typing import Optional


@dataclass
class Task:
    """Represents a single task in the todo list."""

    id: int
    description: str
    is_complete: bool = False

    def __post_init__(self) -> None:
        """Validate task after initialization."""
        if not self.description or not self.description.strip():
            raise ValueError("Task description cannot be empty.")
        if len(self.description.strip()) > 200:
            raise ValueError("Task description cannot exceed 200 characters.")

    def to_dict(self) -> dict:
        """Convert task to dictionary for display."""
        return {
            "id": self.id,
            "description": self.description,
            "is_complete": self.is_complete,
        }
