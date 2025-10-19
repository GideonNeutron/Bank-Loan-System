"""
User Manager Module
===================
Handles user authentication and management for the Bank Loan Management System.
"""

import csv
import os
import hashlib
from typing import Optional, Tuple, Dict

USERS_FILE = "users.csv"


def initialize_users_file():
    """
    Initialize the users CSV file with headers if it doesn't exist.
    """
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(["User ID", "Email", "Password Hash", "First Name", "Last Name"])


def get_next_user_id() -> int:
    """
    Get the next available user ID.

    Returns:
        Next user ID (starting from 1001)
    """
    if not os.path.exists(USERS_FILE):
        return 1001

    try:
        with open(USERS_FILE, 'r') as file:
            reader = csv.DictReader(file)
            rows = list(reader)
            if not rows:
                return 1001
            last_id = max(int(row["User ID"]) for row in rows)
            return last_id + 1
    except Exception:
        return 1001


def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256.

    Args:
        password: Plain text password

    Returns:
        Hashed password
    """
    return hashlib.sha256(password.encode()).hexdigest()




def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email format.

    Args:
        email: Email to validate

    Returns:
        Tuple of (valid: bool, message: str)
    """
    if not email:
        return False, "Email is required"

    email = email.strip().lower()

    # Basic email validation
    if '@' not in email or '.' not in email:
        return False, "Invalid email format"

    if email.count('@') != 1:
        return False, "Invalid email format"

    local, domain = email.split('@')
    if not local or not domain:
        return False, "Invalid email format"

    if '.' not in domain:
        return False, "Invalid email format"

    # Check if email already exists
    if email_exists(email):
        return False, "Email already registered"

    return True, ""


def email_exists(email: str) -> bool:
    """
    Check if an email already exists.

    Args:
        email: Email to check

    Returns:
        True if email exists, False otherwise
    """
    if not os.path.exists(USERS_FILE):
        return False

    email = email.strip().lower()

    try:
        with open(USERS_FILE, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["Email"].lower() == email:
                    return True
    except Exception:
        return False

    return False


def register_user(email: str, password: str, first_name: str, last_name: str) -> Tuple[bool, str, Optional[int]]:
    """
    Register a new user with email and password.

    Args:
        email: User's email address
        password: Plain text password
        first_name: User's first name
        last_name: User's last name

    Returns:
        Tuple of (success: bool, message: str, user_id: Optional[int])
    """
    # Validate inputs
    if not email or not password or not first_name or not last_name:
        return False, "All fields are required", None

    # Validate and sanitize
    first_name = first_name.strip().title()
    last_name = last_name.strip().title()
    email = email.strip().lower()

    if not first_name.replace(' ', '').replace('-', '').isalpha():
        return False, "First name can only contain letters, spaces, and hyphens", None

    if not last_name.replace(' ', '').replace('-', '').isalpha():
        return False, "Last name can only contain letters, spaces, and hyphens", None

    # Validate email
    valid, message = validate_email(email)
    if not valid:
        return False, message, None

    # Validate password
    if len(password) < 4:
        return False, "Password must be at least 4 characters", None

    if len(password) > 50:
        return False, "Password must be 50 characters or less", None

    # Generate user ID
    user_id = get_next_user_id()

    # Save user
    initialize_users_file()
    with open(USERS_FILE, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([user_id, email, hash_password(password), first_name, last_name])

    return True, "Account created successfully", user_id


def authenticate_user(email: str, password: str) -> Tuple[bool, Optional[Dict[str, str]]]:
    """
    Authenticate a user and return user information.

    Args:
        email: Email (case-insensitive)
        password: Plain text password

    Returns:
        Tuple of (success: bool, user_info: Optional[Dict])
        user_info contains: user_id, email, full_name
    """
    if not os.path.exists(USERS_FILE):
        return False, None

    password_hash = hash_password(password)
    email = email.strip().lower()  # Case-insensitive login

    try:
        with open(USERS_FILE, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["Email"].lower() == email and row["Password Hash"] == password_hash:
                    user_info = {
                        "user_id": row["User ID"],
                        "email": row["Email"],
                        "full_name": f"{row['First Name']} {row['Last Name']}"
                    }
                    return True, user_info
    except Exception:
        return False, None

    return False, None


def user_exists(email: str) -> bool:
    """
    Check if an email already exists (case-insensitive).

    Args:
        email: Email to check

    Returns:
        True if email exists, False otherwise
    """
    return email_exists(email)


def get_user_by_id(user_id: int) -> Optional[Dict[str, str]]:
    """
    Get user information by user ID.

    Args:
        user_id: User ID to look up

    Returns:
        User info dictionary or None if not found
    """
    if not os.path.exists(USERS_FILE):
        return None

    try:
        with open(USERS_FILE, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if int(row["User ID"]) == user_id:
                    return {
                        "user_id": row["User ID"],
                        "email": row["Email"],
                        "full_name": f"{row['First Name']} {row['Last Name']}"
                    }
    except Exception:
        return None

    return None
