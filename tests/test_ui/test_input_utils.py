import pytest
from unittest.mock import patch
from todo_console.ui.input_utils import (
    get_int_input,
    get_optional_string,
    get_required_string,
    get_confirmation,
    clean_task_input,
)


class TestGetIntInput:
    """Tests for get_int_input function."""

    @patch("builtins.input", return_value="3")
    def test_get_int_input_valid(self, mock_input):
        """Test valid integer input is accepted."""
        result = get_int_input("Enter number: ", 1, 5)
        assert result == 3

    @patch("builtins.input", side_effect=["0", "6", "2"])
    def test_get_int_input_too_low_then_valid(self, mock_input):
        """Test value below min is rejected then valid accepted."""
        result = get_int_input("Enter number: ", 1, 5)
        assert result == 2

    @patch("builtins.input", side_effect=["abc", "2"])
    def test_get_int_input_non_numeric_then_valid(self, mock_input):
        """Test non-numeric is rejected then valid accepted."""
        result = get_int_input("Enter number: ", 1, 5)
        assert result == 2

    @patch("builtins.input", side_effect=["10", "3"])
    def test_get_int_input_too_high_then_valid(self, mock_input):
        """Test value above max is rejected then valid accepted."""
        result = get_int_input("Enter number: ", 1, 5)
        assert result == 3


class TestGetOptionalString:
    """Tests for get_optional_string function."""

    @patch("builtins.input", return_value="  Hello World  ")
    def test_get_optional_string_trims(self, mock_input):
        """Test optional string is trimmed."""
        result = get_optional_string("Enter text: ")
        assert result == "Hello World"

    @patch("builtins.input", return_value="")
    def test_get_optional_string_empty(self, mock_input):
        """Test empty string is returned as empty."""
        result = get_optional_string("Enter text: ")
        assert result == ""


class TestGetRequiredString:
    """Tests for get_required_string function."""

    @patch("builtins.input", return_value="Hello")
    def test_get_required_string_valid(self, mock_input):
        """Test valid non-empty string is accepted."""
        result = get_required_string("Enter text: ")
        assert result == "Hello"

    @patch("builtins.input", side_effect=["", "  ", "Valid"])
    def test_get_required_string_empty_then_valid(self, mock_input):
        """Test empty input is rejected then valid accepted."""
        result = get_required_string("Enter text: ")
        assert result == "Valid"


class TestGetConfirmation:
    """Tests for get_confirmation function."""

    @patch("builtins.input", return_value="y")
    def test_get_confirmation_yes(self, mock_input):
        """Test 'y' returns True."""
        result = get_confirmation("Continue? (y/n): ")
        assert result is True

    @patch("builtins.input", return_value="yes")
    def test_get_confirmation_yes_full(self, mock_input):
        """Test 'yes' returns True."""
        result = get_confirmation("Continue? (y/n): ")
        assert result is True

    @patch("builtins.input", return_value="n")
    def test_get_confirmation_no(self, mock_input):
        """Test 'n' returns False."""
        result = get_confirmation("Continue? (y/n): ")
        assert result is False

    @patch("builtins.input", return_value="no")
    def test_get_confirmation_no_full(self, mock_input):
        """Test 'no' returns False."""
        result = get_confirmation("Continue? (y/n): ")
        assert result is False

    @patch("builtins.input", side_effect=["maybe", "y"])
    def test_get_confirmation_invalid_then_yes(self, mock_input):
        """Test invalid input is rejected then yes accepted."""
        result = get_confirmation("Continue? (y/n): ")
        assert result is True

    @patch("builtins.input", side_effect=["", "y"])
    def test_get_confirmation_empty_then_yes(self, mock_input):
        """Test empty input is rejected then yes accepted."""
        result = get_confirmation("Continue? (y/n): ")
        assert result is True


class TestCleanTaskInput:
    """Tests for clean_task_input function."""

    def test_clean_task_input_trims(self):
        """Test whitespace is trimmed."""
        result = clean_task_input("  Hello  ")
        assert result == "Hello"

    def test_clean_task_input_preserves_content(self):
        """Test content is preserved."""
        result = clean_task_input("Buy groceries")
        assert result == "Buy groceries"

    def test_clean_task_input_multiple_spaces(self):
        """Test multiple internal spaces are preserved."""
        result = clean_task_input("Buy  groceries")
        assert result == "Buy  groceries"

    def test_clean_task_input_newlines(self):
        """Test newlines are removed."""
        result = clean_task_input("Buy groceries\n")
        assert result == "Buy groceries"
