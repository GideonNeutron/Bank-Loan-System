"""
Login GUI Module
================
Provides login and registration interface for the Bank Loan Management System.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from config import COLORS, FONTS
from user_manager import authenticate_user, register_user, initialize_users_file


class LoginWindow:
    """
    Login and registration window for user authentication.
    """

    def __init__(self, root: tk.Tk, on_login_success):
        """
        Initialize the login window.

        Args:
            root: The Tkinter root window
            on_login_success: Callback function(username, full_name) to call on successful login
        """
        self.root = root
        self.on_login_success = on_login_success
        self.root.title("Bank Loan System - Login")
        self.root.geometry("500x650")
        self.root.resizable(True, True)
        self.root.minsize(500, 650)
        self.root.configure(bg=COLORS["background"])

        # Center window
        self.center_window()

        # Initialize users file
        initialize_users_file()

        # Create login interface
        self.create_widgets()

    def center_window(self):
        """Center the window on screen."""
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - 500) // 2
        y = (screen_height - 650) // 2
        self.root.geometry(f"500x650+{x}+{y}")

    def create_widgets(self):
        """Create and layout all GUI widgets."""
        # Header
        header_frame = tk.Frame(self.root, bg=COLORS["primary"], height=120)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        title_label = tk.Label(
            header_frame,
            text="🏦 Bank Loan System",
            font=("Segoe UI", 20, "bold"),
            bg=COLORS["primary"],
            fg="white"
        )
        title_label.pack(pady=(25, 5))

        subtitle_label = tk.Label(
            header_frame,
            text="Secure Login Portal",
            font=("Segoe UI", 11),
            bg=COLORS["primary"],
            fg="white"
        )
        subtitle_label.pack()

        # Main container
        main_frame = tk.Frame(self.root, bg=COLORS["background"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=30)

        # Login/Register toggle
        self.mode = "login"  # "login" or "register"

        # Mode tabs
        tab_frame = tk.Frame(main_frame, bg=COLORS["background"])
        tab_frame.pack(fill=tk.X, pady=(0, 20))

        self.login_tab_btn = tk.Button(
            tab_frame,
            text="Login",
            command=lambda: self.switch_mode("login"),
            bg=COLORS["primary"],
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.login_tab_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        self.register_tab_btn = tk.Button(
            tab_frame,
            text="Register",
            command=lambda: self.switch_mode("register"),
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 11),
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.register_tab_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0))

        # Form container
        self.form_frame = tk.Frame(main_frame, bg=COLORS["background"])
        self.form_frame.pack(fill=tk.BOTH, expand=True)

        # Create login form (default)
        self.create_login_form()

    def switch_mode(self, mode: str):
        """
        Switch between login and register modes.

        Args:
            mode: "login" or "register"
        """
        self.mode = mode

        # Update tab buttons
        if mode == "login":
            self.login_tab_btn.configure(
                bg=COLORS["primary"],
                fg="white",
                font=("Segoe UI", 11, "bold")
            )
            self.register_tab_btn.configure(
                bg=COLORS["card_bg"],
                fg=COLORS["text"],
                font=("Segoe UI", 11)
            )
        else:
            self.register_tab_btn.configure(
                bg=COLORS["primary"],
                fg="white",
                font=("Segoe UI", 11, "bold")
            )
            self.login_tab_btn.configure(
                bg=COLORS["card_bg"],
                fg=COLORS["text"],
                font=("Segoe UI", 11)
            )

        # Clear and recreate form
        for widget in self.form_frame.winfo_children():
            widget.destroy()

        if mode == "login":
            self.create_login_form()
        else:
            self.create_register_form()

    def create_login_form(self):
        """Create the login form."""
        # Email
        tk.Label(
            self.form_frame,
            text="Email",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(10, 5))

        self.login_email = tk.Entry(
            self.form_frame,
            font=("Segoe UI", 11),
            bg=COLORS["input_bg"],
            relief="solid",
            borderwidth=1
        )
        self.login_email.pack(fill=tk.X, ipady=8)

        # Password
        tk.Label(
            self.form_frame,
            text="Password",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(20, 5))

        self.login_password = tk.Entry(
            self.form_frame,
            font=("Segoe UI", 11),
            bg=COLORS["input_bg"],
            relief="solid",
            borderwidth=1,
            show="●"
        )
        self.login_password.pack(fill=tk.X, ipady=8)

        # Bind Enter key
        self.login_password.bind("<Return>", lambda e: self.handle_login())

        # Login button
        tk.Button(
            self.form_frame,
            text="Login",
            command=self.handle_login,
            bg=COLORS["success"],
            fg="white",
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            pady=12,
            cursor="hand2"
        ).pack(fill=tk.X, pady=(30, 10))

        # Info
        tk.Label(
            self.form_frame,
            text="Don't have an account? Click 'Register' above",
            font=("Segoe UI", 9),
            bg=COLORS["background"],
            fg=COLORS["text_light"]
        ).pack(pady=(20, 0))

    def create_register_form(self):
        """Create the registration form."""
        # First Name
        tk.Label(
            self.form_frame,
            text="First Name",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(5, 3))

        self.register_firstname = tk.Entry(
            self.form_frame,
            font=("Segoe UI", 11),
            bg=COLORS["input_bg"],
            relief="solid",
            borderwidth=1
        )
        self.register_firstname.pack(fill=tk.X, ipady=6)

        # Last Name
        tk.Label(
            self.form_frame,
            text="Last Name",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(12, 3))

        self.register_lastname = tk.Entry(
            self.form_frame,
            font=("Segoe UI", 11),
            bg=COLORS["input_bg"],
            relief="solid",
            borderwidth=1
        )
        self.register_lastname.pack(fill=tk.X, ipady=6)

        # Email
        tk.Label(
            self.form_frame,
            text="Email",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(12, 3))

        self.register_email = tk.Entry(
            self.form_frame,
            font=("Segoe UI", 11),
            bg=COLORS["input_bg"],
            relief="solid",
            borderwidth=1
        )
        self.register_email.pack(fill=tk.X, ipady=6)

        # Password
        tk.Label(
            self.form_frame,
            text="Password",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(12, 3))

        self.register_password = tk.Entry(
            self.form_frame,
            font=("Segoe UI", 11),
            bg=COLORS["input_bg"],
            relief="solid",
            borderwidth=1,
            show="●"
        )
        self.register_password.pack(fill=tk.X, ipady=6)

        # Confirm Password
        tk.Label(
            self.form_frame,
            text="Confirm Password",
            font=("Segoe UI", 10, "bold"),
            bg=COLORS["background"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(12, 3))

        self.register_confirm = tk.Entry(
            self.form_frame,
            font=("Segoe UI", 11),
            bg=COLORS["input_bg"],
            relief="solid",
            borderwidth=1,
            show="●"
        )
        self.register_confirm.pack(fill=tk.X, ipady=6)

        # Bind Enter key
        self.register_confirm.bind("<Return>", lambda e: self.handle_register())

        # Register button
        tk.Button(
            self.form_frame,
            text="Create Account",
            command=self.handle_register,
            bg=COLORS["primary"],
            fg="white",
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            pady=10,
            cursor="hand2"
        ).pack(fill=tk.X, pady=(20, 8))

        # Info
        tk.Label(
            self.form_frame,
            text="Already have an account? Click 'Login' above",
            font=("Segoe UI", 9),
            bg=COLORS["background"],
            fg=COLORS["text_light"]
        ).pack(pady=(10, 0))

    def handle_login(self):
        """Handle login button click."""
        email = self.login_email.get().strip()
        password = self.login_password.get()

        if not email or not password:
            messagebox.showerror("Error", "Please enter email and password")
            return

        success, user_info = authenticate_user(email, password)

        if success:
            self.root.destroy()
            # Pass user_id and full_name to callback
            self.on_login_success(user_info["user_id"], user_info["full_name"])
        else:
            messagebox.showerror("Login Failed", "Invalid email or password")
            self.login_password.delete(0, tk.END)

    def handle_register(self):
        """Handle registration button click."""
        first_name = self.register_firstname.get().strip()
        last_name = self.register_lastname.get().strip()
        email = self.register_email.get().strip()
        password = self.register_password.get()
        confirm = self.register_confirm.get()

        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match")
            return

        success, message, user_id = register_user(email, password, first_name, last_name)

        if success:
            messagebox.showinfo("Success", "Account created successfully!")
            self.switch_mode("login")
            self.login_email.delete(0, tk.END)
            self.login_email.insert(0, email)
            self.login_password.delete(0, tk.END)
            self.login_password.focus()
        else:
            messagebox.showerror("Registration Failed", message)
