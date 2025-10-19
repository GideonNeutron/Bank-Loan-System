"""
Validation Module
=================
Contains all input validation functions for the Bank Loan Management System.
"""

from typing import Tuple
from config import LOAN_TYPES


def validate_positive_number(value: str, field_name: str) -> Tuple[bool, float, str]:
    """
    Validate that input is a positive number.

    Args:
        value: String value to validate
        field_name: Name of the field for error messages

    Returns:
        Tuple of (is_valid, parsed_value, error_message)
    """
    try:
        num = float(value)
        if num <= 0:
            return False, 0.0, f"{field_name} must be greater than zero."
        return True, num, ""
    except ValueError:
        return False, 0.0, f"{field_name} must be a valid number."


def validate_term(term: float, loan_type: str) -> Tuple[bool, str]:
    """
    Validate that the loan term is within acceptable limits.

    Args:
        term: Requested loan term in years
        loan_type: Type of loan

    Returns:
        Tuple of (is_valid, error_message)
    """
    max_term = LOAN_TYPES[loan_type]["max_term"]

    if term <= 0:
        return False, "Loan term must be greater than zero."

    if term > max_term:
        return False, f"Loan term cannot exceed {max_term} years for {loan_type}."

    return True, ""


def sanitize_input(value: str) -> str:
    """
    Remove unwanted characters from input (like currency symbols).

    Args:
        value: Input string

    Returns:
        Sanitized string
    """
    # Remove common currency symbols and commas
    return value.replace('$', '').replace(',', '').strip()
