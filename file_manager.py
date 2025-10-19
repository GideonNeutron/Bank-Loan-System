"""
File Manager Module
===================
Handles all file operations for the Bank Loan Management System.
"""

import csv
import os
from datetime import datetime
from config import LOAN_RECORDS_FILE


def initialize_csv_file():
    """
    Initialize the loan records CSV file with headers if it doesn't exist.
    """
    if not os.path.exists(LOAN_RECORDS_FILE):
        with open(LOAN_RECORDS_FILE, 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([
                "User ID", "Loan Type", "Loan Amount", "Interest Rate",
                "Term (Years)", "Monthly Payment", "Total Interest",
                "Date", "Time"
            ])


def save_loan_record(user_id: str, loan_type: str, loan_amount: float, interest_rate: float,
                    term_years: float, monthly_payment: float,
                    total_interest: float):
    """
    Save a loan record to the CSV file.

    Args:
        user_id: User ID of the user creating the loan
        loan_type: Type of loan (Housing, Auto, Personal)
        loan_amount: Principal amount
        interest_rate: Annual interest rate
        term_years: Loan term in years
        monthly_payment: Calculated monthly payment
        total_interest: Total interest over loan lifetime
    """
    with open(LOAN_RECORDS_FILE, 'a', newline='') as file:
        writer = csv.writer(file)
        now = datetime.now()
        writer.writerow([
            user_id,
            loan_type,
            f"{loan_amount:.2f}",
            f"{interest_rate:.2f}%",
            f"{term_years:.1f}",
            f"{monthly_payment:.2f}",
            f"{total_interest:.2f}",
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S")
        ])


def read_loan_records() -> str:
    """
    Read and return all loan records from the CSV file.

    """
    if not os.path.exists(LOAN_RECORDS_FILE):
        return "No loan records found."

    try:
        with open(LOAN_RECORDS_FILE, 'r') as file:
            return file.read()
    except Exception as e:
        return f"Error reading loan records: {str(e)}"


def get_loan_count() -> int:
    """
    Get the total number of loan records.
s
    """
    if not os.path.exists(LOAN_RECORDS_FILE):
        return 0

    try:
        with open(LOAN_RECORDS_FILE, 'r') as file:
            reader = csv.reader(file)
            return max(0, sum(1 for row in reader) - 1)  # Exclude header
    except Exception:
        return 0
