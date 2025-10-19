"""
Bank Loan Management System - Main Entry Point
==============================================

"""

import tkinter as tk
from gui import BankLoanApp
from login_gui import LoginWindow


def on_login_success(user_id: str, full_name: str):
    """
    Callback function called after successful login.
    Creates the main application window.

    Args:
        user_id: Logged in user's ID
        full_name: User's full name
    """
    # Create main application window
    root = tk.Tk()

    # Set window to fit nicely on screen
    root.update_idletasks()

    # Get screen dimensions
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    # Center the window
    x = (screen_width - 980) // 2
    y = (screen_height - 820) // 2
    root.geometry(f"980x820+{x}+{y}")

    # Create application instance with user info
    app = BankLoanApp(root, user_id, full_name)

    # Start main event loop
    root.mainloop()


def main():
    """
    Main entry point for the Bank Loan Management System application.
    Shows login window first, then creates main app on successful login.
    """
    # Create login window
    login_root = tk.Tk()
    login_window = LoginWindow(login_root, on_login_success)

    # Start login event loop
    login_root.mainloop()


if __name__ == "__main__":
    main()
