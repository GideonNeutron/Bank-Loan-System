"""
Calculations Module
===================
"""

from typing import Optional, Tuple
from config import MAX_DEBT_RATIO


def calculate_monthly_payment(principal: float, annual_rate: float, term_years: float) -> float:
    """
    Calculate the monthly payment for a loan using the standard amortization formula.

    Formula: M = P × r × (1 + r)^n / ((1 + r)^n - 1)
    Where:
        M = Monthly payment
        P = Loan amount (principal)
        r = Monthly interest rate (annual_rate / 100 / 12)
        n = Total number of payments (term_years × 12)

    Args:
        principal: The loan amount
        annual_rate: Annual interest rate as a percentage (e.g., 5.2 for 5.2%)
        term_years: Loan term in years

    Returns:
        Monthly payment amount

    Example:
        >>> calculate_monthly_payment(100000, 5.2, 20)
        672.89
    """
    # Convert annual rate to monthly rate (as decimal)
    r = annual_rate / 100.0 / 12.0

    # Calculate total number of monthly payments
    n = term_years * 12

    # Handle zero interest rate case
    if r == 0:
        return principal / n

    # Apply standard amortization formula
    numerator = principal * r * (1 + r) ** n
    denominator = (1 + r) ** n - 1

    return numerator / denominator


def calculate_total_interest(monthly_payment: float, principal: float, term_years: float) -> float:
    """
    Calculate the total interest paid over the life of the loan.

    Args:
        monthly_payment: The monthly payment amount
        principal: The original loan amount
        term_years: Loan term in years

    Returns:
        Total interest paid
    """
    total_payments = monthly_payment * term_years * 12
    return total_payments - principal


def check_debt_ratio(monthly_payment: float, monthly_income: float) -> Tuple[bool, float]:
    """
    Check if the monthly payment exceeds the maximum debt-to-income ratio.
    """
    if monthly_income <= 0:
        return False, 0.0

    debt_ratio = (monthly_payment / monthly_income) * 100
    is_valid = monthly_payment <= (MAX_DEBT_RATIO * monthly_income)

    return is_valid, debt_ratio


def suggest_extended_term(principal: float, annual_rate: float,
                         monthly_income: float, max_term: float) -> Optional[float]:
    """
    Suggest an extended loan term to meet the debt ratio requirement.
    """
    max_payment = MAX_DEBT_RATIO * monthly_income

    # Try incremental terms from current to maximum
    for term in range(1, int(max_term) + 1):
        monthly_payment = calculate_monthly_payment(principal, annual_rate, term)
        if monthly_payment <= max_payment:
            return float(term)

    return None


def calculate_max_loan_amount(annual_rate: float, term_years: float, max_payment: float) -> float:
    """
    Calculate maximum loan amount based on maximum affordable payment.
    """
    r = annual_rate / 100.0 / 12.0
    n = term_years * 12

    if r == 0:
        return max_payment * n

    # Rearrange formula to solve for P
    max_principal = max_payment * ((1 + r) ** n - 1) / (r * (1 + r) ** n)
    return max_principal
