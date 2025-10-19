"""
Configuration Module
====================
Contains all constants and configuration settings for the Bank Loan Management System.
"""

# File for storing loan records
LOAN_RECORDS_FILE = "loan_records.csv"

# Loan type configurations: {name: (interest_rate, max_term_years)}
LOAN_TYPES = {
    "Housing Loan": {"rate": 5.2, "max_term": 25},
    "Auto Loan": {"rate": 7.5, "max_term": 6},
    "Personal Loan": {"rate": 9.6, "max_term": 10}
}

# Maximum debt-to-income ratio (50% of monthly income)
MAX_DEBT_RATIO = 0.50

# UI Colors - Modern Professional Theme
COLORS = {
    "primary": "#1a237e",        # Deep indigo blue
    "primary_light": "#3949ab",  # Lighter indigo
    "accent": "#00897b",         # Teal accent
    "success": "#2e7d32",        # Deep green
    "success_light": "#e8f5e9",  # Light green bg
    "error": "#d32f2f",          # Deep red for errors/warnings
    "error_light": "#ffebee",    # Light red bg
    "warning": "#f57c00",        # Deep orange (unused)
    "warning_light": "#fff3e0",  # Light orange bg (unused)
    "background": "#f8f9fa",     # Off-white
    "card_bg": "#ffffff",        # Pure white
    "text": "#212529",           # Dark gray text
    "text_light": "#6c757d",     # Light gray text
    "border": "#dee2e6",         # Light border
    "input_bg": "#ffffff"        # White input
}

# UI Fonts
FONTS = {
    "title": ("Segoe UI", 20, "bold"),
    "heading": ("Segoe UI", 11, "bold"),
    "normal": ("Segoe UI", 10),
    "small": ("Segoe UI", 9),
    "monospace": ("Consolas", 9)
}
