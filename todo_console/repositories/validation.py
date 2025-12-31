def validate_description(description: str) -> str:
    """Validate task description."""
    cleaned = description.strip()
    if not cleaned:
        raise ValueError("Task description cannot be empty. Please enter a task description.")
    if len(cleaned) > 200:
        raise ValueError("Task description cannot exceed 200 characters.")
    return cleaned
