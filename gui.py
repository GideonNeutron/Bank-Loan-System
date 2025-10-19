"""
GUI Module
==========
Contains the main graphical user interface for the Bank Loan Management System.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import Optional
import csv

from config import LOAN_TYPES, MAX_DEBT_RATIO, COLORS, FONTS, LOAN_RECORDS_FILE
from calculations import (
    calculate_monthly_payment,
    calculate_total_interest,
    check_debt_ratio,
    suggest_extended_term,
    calculate_max_loan_amount
)
from validation import validate_positive_number, validate_term, sanitize_input
from file_manager import initialize_csv_file, save_loan_record, read_loan_records


class BankLoanApp:
    """
    Main application class for the Bank Loan Management System.
    Provides a modern GUI interface for loan calculations and management.
    """

    def __init__(self, root: tk.Tk, user_id: str, full_name: str):
        """
        Initialize the Bank Loan Application.
        """
        self.root = root
        self.user_id = user_id
        self.full_name = full_name
        self.root.title(f"Bank Loan Management System - Welcome, {full_name}")
        self.root.geometry("980x820")
        self.root.resizable(True, True)
        self.root.minsize(980, 820)
        self.root.configure(bg=COLORS["background"])

        # Initialize CSV file
        initialize_csv_file()

        # Configure styling
        self.setup_styles()

        # Create GUI components
        self.create_widgets()

        # Store last calculation for confirmation
        self.last_calculation = None

    def setup_styles(self):
        """Configure ttk styles for a modern professional appearance."""
        style = ttk.Style()
        style.theme_use('clam')

        # Configure LabelFrame
        style.configure('Card.TLabelframe',
                       background=COLORS["card_bg"],
                       borderwidth=0,
                       relief="flat")
        style.configure('Card.TLabelframe.Label',
                       background=COLORS["card_bg"],
                       foreground=COLORS["text"],
                       font=FONTS["heading"],
                       padding=5)

        # Configure labels
        style.configure('TLabel',
                       background=COLORS["card_bg"],
                       foreground=COLORS["text"],
                       font=FONTS["normal"])

        # Configure radio buttons
        style.configure('TRadiobutton',
                       background=COLORS["card_bg"],
                       foreground=COLORS["text"],
                       font=FONTS["normal"])

        # Configure entries
        style.configure('TEntry',
                       fieldbackground=COLORS["input_bg"],
                       borderwidth=1,
                       relief="solid")

        # Configure buttons
        style.configure('Primary.TButton',
                       font=FONTS["heading"],
                       borderwidth=0,
                       relief="flat",
                       padding=(20, 12))

        style.map('Primary.TButton',
                 background=[('active', COLORS["primary_light"]),
                            ('!active', COLORS["primary"])],
                 foreground=[('active', 'white'), ('!active', 'white')])

        style.configure('Secondary.TButton',
                       font=FONTS["normal"],
                       borderwidth=1,
                       padding=(15, 10))

        style.configure('Success.TButton',
                       font=FONTS["heading"],
                       padding=(20, 10))

    def create_widgets(self):
        """Create and layout all GUI widgets."""
        # Title bar
        self.create_title_bar()

        # Scrollable main container so large status cards don't push results off-screen
        container_outer = tk.Frame(self.root, bg=COLORS["background"])
        container_outer.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))

        self.main_canvas = tk.Canvas(
            container_outer,
            bg=COLORS["background"],
            highlightthickness=0
        )
        v_scroll = ttk.Scrollbar(container_outer, orient="vertical", command=self.main_canvas.yview)
        self.main_canvas.configure(yscrollcommand=v_scroll.set)

        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.main_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Frame inside canvas that will hold all sections
        self.main_frame = tk.Frame(self.main_canvas, bg=COLORS["background"])
        self.main_canvas.create_window((0, 0), window=self.main_frame, anchor="nw")

        # Keep scrollregion updated
        self.main_frame.bind(
            "<Configure>",
            lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
        )

        # Mouse wheel support (Windows)
        self.main_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Loan Type Selection
        self.create_loan_type_section(self.main_frame)

        # Loan Details Input
        self.create_input_section(self.main_frame)

        # Action Buttons
        self.create_button_section(self.main_frame)

        # Status/Confirmation Area (ALWAYS VISIBLE)
        self.create_status_section(self.main_frame)

        # Results Display
        self.create_results_section(self.main_frame)

        # Information Panel
        self.create_info_panel(self.main_frame)

    def create_title_bar(self):
        """Create the application title bar."""
        title_frame = tk.Frame(self.root, bg=COLORS["primary"], height=80)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        # Title with icon
        title_label = tk.Label(
            title_frame,
            text="🏦 Bank Loan Management System",
            font=FONTS["title"],
            bg=COLORS["primary"],
            fg="white"
        )
        title_label.pack(side=tk.TOP, pady=(15, 5))

        # Subtitle
        subtitle_label = tk.Label(
            title_frame,
            text="Calculate and manage your loans with ease",
            font=FONTS["small"],
            bg=COLORS["primary"],
            fg="white"
        )
        subtitle_label.pack(side=tk.TOP)

    def create_loan_type_section(self, parent: tk.Frame):
        """
        Create the loan type selection section with modern card design.

        Args:
            parent: Parent frame
        """
        section_frame = ttk.LabelFrame(
            parent,
            text="  Select Loan Type  ",
            style='Card.TLabelframe',
            padding=15
        )
        section_frame.pack(fill=tk.X, pady=(15, 12))

        # Add shadow effect
        section_frame.configure(relief="raised", borderwidth=1)

        # Loan type variable
        self.loan_type_var = tk.StringVar(value="Housing Loan")

        # Create styled radio buttons
        for idx, (loan_name, loan_info) in enumerate(LOAN_TYPES.items()):
            # Container for each radio option
            radio_frame = tk.Frame(section_frame, bg=COLORS["card_bg"])
            radio_frame.pack(fill=tk.X, pady=8)

            radio = ttk.Radiobutton(
                radio_frame,
                text=f"{loan_name}",
                variable=self.loan_type_var,
                value=loan_name,
                command=self.on_loan_type_change
            )
            radio.pack(side=tk.LEFT)

            # Info label
            info_label = tk.Label(
                radio_frame,
                text=f"({loan_info['rate']}% APR, max {loan_info['max_term']} years)",
                font=FONTS["small"],
                bg=COLORS["card_bg"],
                fg=COLORS["text_light"]
            )
            info_label.pack(side=tk.LEFT, padx=(10, 0))

    def create_input_section(self, parent: tk.Frame):
        """
        Create the input fields section with modern design.

        Args:
            parent: Parent frame
        """
        section_frame = ttk.LabelFrame(
            parent,
            text="  Loan Details  ",
            style='Card.TLabelframe',
            padding=15
        )
        section_frame.pack(fill=tk.X, pady=(0, 12))
        section_frame.configure(relief="raised", borderwidth=1)

        # Create input grid
        inputs = [
            ("Loan Amount ($):", "loan_amount"),
            ("Loan Term (years):", "loan_term"),
            ("Monthly Income ($):", "monthly_income")
        ]

        for idx, (label_text, var_name) in enumerate(inputs):
            # Label
            label = tk.Label(
                section_frame,
                text=label_text,
                font=FONTS["normal"],
                bg=COLORS["card_bg"],
                fg=COLORS["text"],
                anchor=tk.W
            )
            label.grid(row=idx, column=0, sticky=tk.W, pady=12, padx=(0, 15))

            # Entry
            var = tk.StringVar()
            setattr(self, f"{var_name}_var", var)

            entry = ttk.Entry(
                section_frame,
                textvariable=var,
                font=FONTS["normal"],
                width=40
            )
            entry.grid(row=idx, column=1, sticky=(tk.W, tk.E), pady=12)

        # Configure column weights
        section_frame.columnconfigure(1, weight=1)

    def create_button_section(self, parent: tk.Frame):
        """
        Create the action buttons section with proper sizing.

        Args:
            parent: Parent frame
        """
        button_frame = tk.Frame(parent, bg=COLORS["background"])
        button_frame.pack(fill=tk.X, pady=(0, 15))

        # Primary Calculate button (larger, stands out)
        calc_btn_frame = tk.Frame(button_frame, bg=COLORS["background"])
        calc_btn_frame.pack(fill=tk.X, pady=(0, 10))

        self.calculate_btn = tk.Button(
            calc_btn_frame,
            text="Calculate Loan",
            command=self.calculate_loan,
            font=FONTS["heading"],
            bg=COLORS["primary"],
            fg="white",
            activebackground=COLORS["primary_light"],
            activeforeground="white",
            cursor="hand2",
            relief="flat",
            borderwidth=0,
            padx=30,
            pady=15
        )
        self.calculate_btn.pack(fill=tk.X)

        # Secondary buttons (same size, in a row)
        secondary_frame = tk.Frame(button_frame, bg=COLORS["background"])
        secondary_frame.pack(fill=tk.X)

        # Clear button
        clear_btn = tk.Button(
            secondary_frame,
            text="Clear Form",
            command=self.clear_form,
            font=FONTS["normal"],
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            activebackground=COLORS["border"],
            cursor="hand2",
            relief="solid",
            borderwidth=1,
            padx=15,
            pady=10
        )
        clear_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        # View Records button
        view_btn = tk.Button(
            secondary_frame,
            text="View Loan Records",
            command=self.view_records,
            font=FONTS["normal"],
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            activebackground=COLORS["border"],
            cursor="hand2",
            relief="solid",
            borderwidth=1,
            padx=15,
            pady=10
        )
        view_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0))

    def create_status_section(self, parent: tk.Frame):
        """
        Create the status/confirmation section.
        """
        self.status_frame = tk.Frame(parent, bg=COLORS["background"])
        self.status_frame.pack(fill=tk.X, expand=False, pady=(0, 10))

    def create_results_section(self, parent: tk.Frame):
        """
        Create the results display section.
        """
        section_frame = ttk.LabelFrame(
            parent,
            text="  Calculation Results  ",
            style='Card.TLabelframe',
            padding=15
        )
        section_frame.pack(fill=tk.X, expand=False, pady=(0, 10))
        section_frame.configure(relief="raised", borderwidth=1)

        # Results text widget with fixed comfortable height
        self.results_text = scrolledtext.ScrolledText(
            section_frame,
            height=10,
            wrap=tk.WORD,
            font=FONTS["monospace"],
            state='disabled',
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            borderwidth=0,
            relief="flat"
        )
        # Allow the results box to expand inside the scrollable area
        self.results_text.pack(fill=tk.BOTH, expand=True)

        # Initial message
        self.display_results("💡 Select loan type and enter details to calculate your loan.")

    def create_info_panel(self, parent: tk.Frame):
        """
        Create the information panel.

        """
        info_frame = tk.Frame(parent, bg=COLORS["primary_light"], relief="flat")
        info_frame.pack(fill=tk.X, expand=False)

        info_text = (
            "💡 Note: Monthly payment must not exceed 50% of your monthly income. "
            "The system will suggest adjustments if needed."
        )
        info_label = tk.Label(
            info_frame,
            text=info_text,
            font=FONTS["small"],
            bg=COLORS["primary_light"],
            fg="white",
            wraplength=900,
            pady=10,
            padx=15
        )
        info_label.pack()

    def on_loan_type_change(self):
        """Handle loan type selection changes."""
        self.clear_status_section()
        self.last_calculation = None

    def calculate_loan(self):
        """
        Main calculation method - validates inputs, calculates loan,
        checks debt ratio, and displays results.
        """
        # Clear previous status
        self.clear_status_section()
        self.last_calculation = None

        # Get selected loan type
        loan_type = self.loan_type_var.get()
        loan_config = LOAN_TYPES[loan_type]

        # Sanitize and validate loan amount
        valid, loan_amount, error = validate_positive_number(
            sanitize_input(self.loan_amount_var.get()),
            "Loan Amount"
        )
        if not valid:
            self.show_error(error)
            return

        # Sanitize and validate loan term
        valid, term_years, error = validate_positive_number(
            sanitize_input(self.loan_term_var.get()),
            "Loan Term"
        )
        if not valid:
            self.show_error(error)
            return

        valid, error = validate_term(term_years, loan_type)
        if not valid:
            self.show_error(error)
            return

        # Sanitize and validate monthly income
        valid, monthly_income, error = validate_positive_number(
            sanitize_input(self.monthly_income_var.get()),
            "Monthly Income"
        )
        if not valid:
            self.show_error(error)
            return

        # Calculate loan metrics
        annual_rate = loan_config["rate"]
        monthly_payment = calculate_monthly_payment(loan_amount, annual_rate, term_years)
        total_interest = calculate_total_interest(monthly_payment, loan_amount, term_years)

        # Check debt ratio
        is_valid, debt_ratio = check_debt_ratio(monthly_payment, monthly_income)

        # Store calculation for confirmation
        self.last_calculation = {
            "loan_type": loan_type,
            "loan_amount": loan_amount,
            "annual_rate": annual_rate,
            "term_years": term_years,
            "monthly_payment": monthly_payment,
            "total_interest": total_interest,
            "monthly_income": monthly_income,
            "debt_ratio": debt_ratio,
            "is_valid": is_valid
        }

        # Build results display
        results = self.format_loan_summary(
            loan_type, loan_amount, annual_rate, term_years,
            monthly_payment, total_interest, monthly_income, debt_ratio, is_valid
        )

        self.display_results(results)

        # Handle debt ratio violations or show confirmation
        if not is_valid:
            self.handle_debt_ratio_violation(
                loan_amount, annual_rate, monthly_income,
                loan_config["max_term"], loan_type, monthly_payment
            )
        else:
            # Show inline confirmation
            self.show_confirmation_section(monthly_payment, total_interest)

    def format_loan_summary(self, loan_type: str, loan_amount: float,
                           annual_rate: float, term_years: float,
                           monthly_payment: float, total_interest: float,
                           monthly_income: float, debt_ratio: float,
                           is_valid: bool) -> str:
        """Format loan calculation results for display."""
        total_amount = loan_amount + total_interest
        status_icon = '✓' if is_valid else '⚠'
        status_text = 'APPROVED' if is_valid else 'EXCEEDS LIMIT'

        summary = f"""
╔══════════════════════════════════════════════════════════════════════╗
║               LOAN CALCULATION SUMMARY                               ║
╚══════════════════════════════════════════════════════════════════════╝

  Loan Type:            {loan_type}
  Principal Amount:     ${loan_amount:,.2f}
  Interest Rate:        {annual_rate}% APR
  Loan Term:            {term_years} years ({int(term_years * 12)} months)

╔══════════════════════════════════════════════════════════════════════╗
║               PAYMENT BREAKDOWN                                      ║
╚══════════════════════════════════════════════════════════════════════╝

  💰 Monthly Payment:    ${monthly_payment:,.2f}
  📊 Total Interest:     ${total_interest:,.2f}
  💵 Total to Pay:       ${total_amount:,.2f}

╔══════════════════════════════════════════════════════════════════════╗
║               DEBT RATIO ANALYSIS                                    ║
╚══════════════════════════════════════════════════════════════════════╝

  Monthly Income:       ${monthly_income:,.2f}
  Debt Ratio:           {debt_ratio:.2f}% (Max: {MAX_DEBT_RATIO * 100}%)
  {status_icon} Status:             {status_text}
"""

        if not is_valid:
            max_payment = MAX_DEBT_RATIO * monthly_income
            summary += f"""
  ⚠️  WARNING: Payment ${monthly_payment:,.2f} exceeds limit
                (Max allowed: ${max_payment:,.2f})
"""

        return summary

    def show_confirmation_section(self, monthly_payment: float, total_interest: float):
        """Show clean confirmation section with save button."""
        # Info message - compact single line
        info_label = tk.Label(
            self.status_frame,
            text=f"✓ Ready to Save  |  Monthly: ${monthly_payment:,.2f}  |  Interest: ${total_interest:,.2f}",
            bg=COLORS["success_light"],
            fg=COLORS["success"],
            font=("Segoe UI", 10, "bold"),
            pady=10,
            relief="solid",
            borderwidth=1
        )
        info_label.pack(fill=tk.X, padx=10, pady=(5, 8))

        # LARGE SAVE BUTTON - Very visible
        save_btn = tk.Button(
            self.status_frame,
            text="💾 SAVE LOAN RECORD",
            command=self.confirm_and_save_loan,
            bg=COLORS["success"],
            fg="white",
            font=("Segoe UI", 14, "bold"),
            activebackground=COLORS["primary"],
            activeforeground="white",
            relief="raised",
            borderwidth=2,
            height=2,
            cursor="hand2"
        )
        save_btn.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Force immediate rendering
        self.status_frame.update_idletasks()
        self.root.update_idletasks()

    def confirm_and_save_loan(self):
        """Confirm and save the loan record."""
        if not self.last_calculation:
            return

        calc = self.last_calculation

        save_loan_record(
            self.user_id,
            calc["loan_type"],
            calc["loan_amount"],
            calc["annual_rate"],
            calc["term_years"],
            calc["monthly_payment"],
            calc["total_interest"]
        )

        # Show clean success message
        self.clear_status_section()

        success_frame = tk.Frame(
            self.status_frame,
            bg=COLORS["success_light"],
            relief="solid",
            borderwidth=1,
            highlightbackground=COLORS["success"],
            highlightthickness=2
        )
        success_frame.pack(fill=tk.X, pady=5, padx=10)

        success_label = tk.Label(
            success_frame,
            text="✓ Loan Saved Successfully!",
            font=("Segoe UI", 12, "bold"),
            bg=COLORS["success_light"],
            fg=COLORS["success"],
            pady=18
        )
        success_label.pack()

        # Reset after 3 seconds
        self.root.after(3000, self.clear_status_section)

    def handle_debt_ratio_violation(self, loan_amount: float, annual_rate: float,
                                   monthly_income: float, max_term: float,
                                   loan_type: str, current_payment: float):
        """Handle debt ratio violations with inline suggestions."""
        # Create error card (RED)
        error_frame = tk.Frame(
            self.status_frame,
            bg=COLORS["error_light"],
            relief="raised",
            borderwidth=1
        )
        error_frame.pack(fill=tk.X)

        # Error header
        header_frame = tk.Frame(error_frame, bg=COLORS["error"], height=45)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        error_label = tk.Label(
            header_frame,
            text="⚠ Debt Ratio Exceeded - Adjust Loan Details",
            font=FONTS["heading"],
            bg=COLORS["error"],
            fg="white"
        )
        error_label.pack(expand=True)

        # Content frame
        content_frame = tk.Frame(error_frame, bg=COLORS["error_light"], pady=15, padx=20)
        content_frame.pack(fill=tk.X)

        # Suggest extended term
        suggested_term = suggest_extended_term(
            loan_amount, annual_rate, monthly_income, max_term
        )

        if suggested_term:
            new_payment = calculate_monthly_payment(
                loan_amount, annual_rate, suggested_term
            )

            suggestion_text = (
                f"💡 Suggestion: Extend loan term to {suggested_term:.0f} years\n"
                f"New monthly payment: ${new_payment:,.2f} "
                f"(Max allowed: ${MAX_DEBT_RATIO * monthly_income:,.2f})"
            )

            suggestion_label = tk.Label(
                content_frame,
                text=suggestion_text,
                font=FONTS["normal"],
                bg=COLORS["error_light"],
                fg=COLORS["text"],
                justify=tk.LEFT
            )
            suggestion_label.pack(pady=(0, 15))

            # Apply suggestion button
            apply_btn = tk.Button(
                content_frame,
                text="✓ Apply Suggested Term",
                command=lambda: self.apply_suggestion(suggested_term),
                font=FONTS["normal"],
                bg=COLORS["error"],
                fg="white",
                activebackground=COLORS["error"],
                cursor="hand2",
                relief="flat",
                padx=20,
                pady=10
            )
            apply_btn.pack()
        else:
            # Calculate maximum affordable loan amount
            max_payment = MAX_DEBT_RATIO * monthly_income
            max_affordable = calculate_max_loan_amount(
                annual_rate, max_term, max_payment
            )

            suggestion_text = (
                f"❌ Loan not feasible within debt ratio limits\n\n"
                f"💡 Maximum affordable loan at {max_term} years: ${max_affordable:,.2f}\n"
                f"Please reduce your loan amount or increase your income."
            )

            suggestion_label = tk.Label(
                content_frame,
                text=suggestion_text,
                font=FONTS["normal"],
                bg=COLORS["error_light"],
                fg=COLORS["text"],
                justify=tk.LEFT
            )
            suggestion_label.pack()

    def apply_suggestion(self, suggested_term: float):
        """Apply the suggested term and recalculate."""
        self.loan_term_var.set(str(suggested_term))
        self.calculate_loan()

    def clear_status_section(self):
        """Clear the status/confirmation section."""
        for widget in self.status_frame.winfo_children():
            widget.destroy()

    def show_error(self, error_message: str):
        """Show error message in results area."""
        self.display_results(f"❌ ERROR\n\n{error_message}\n\nPlease correct the input and try again.")

    def display_results(self, text: str):
        """Display results in the results text widget."""
        self.results_text.config(state='normal')
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, text)
        self.results_text.config(state='disabled')

    def clear_form(self):
        """Clear all input fields and results."""
        self.loan_amount_var.set("")
        self.loan_term_var.set("")
        self.monthly_income_var.set("")
        self.loan_type_var.set("Housing Loan")
        self.clear_status_section()
        self.last_calculation = None
        self.display_results("Form cleared. Please enter new loan details.")

    def view_records(self):
        """Open a modern window to view all saved loan records in table format."""
        # Create new window
        records_window = tk.Toplevel(self.root)
        records_window.title("Loan Records")
        records_window.geometry("1100x600")
        records_window.configure(bg=COLORS["background"])

        # Title bar
        title_frame = tk.Frame(records_window, bg=COLORS["primary"], height=70)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        title_label = tk.Label(
            title_frame,
            text="📋 Loan Records",
            font=FONTS["title"],
            bg=COLORS["primary"],
            fg="white"
        )
        title_label.pack(expand=True)

        # Main content frame
        content_frame = tk.Frame(records_window, bg=COLORS["background"], padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Create treeview for table display
        tree_frame = tk.Frame(content_frame, bg=COLORS["card_bg"], relief="raised", borderwidth=1)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")

        # Treeview
        tree = ttk.Treeview(
            tree_frame,
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            selectmode='browse'
        )

        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)

        # Define columns
        columns = ("Loan Type", "Amount", "Rate", "Term", "Monthly Payment", "Total Interest", "Date", "Time")
        tree['columns'] = columns
        tree['show'] = 'headings'

        # Format columns
        column_widths = {
            "Loan Type": 130,
            "Amount": 110,
            "Rate": 80,
            "Term": 90,
            "Monthly Payment": 140,
            "Total Interest": 130,
            "Date": 120,
            "Time": 100
        }

        for col in columns:
            tree.heading(col, text=col, anchor=tk.W)
            tree.column(col, width=column_widths.get(col, 100), anchor=tk.W)

        # Load and display records
        try:
            with open(LOAN_RECORDS_FILE, 'r') as file:
                reader = csv.DictReader(file)
                all_records = list(reader)

                # Filter records for current user (by User ID)
                records = [r for r in all_records if r.get("User ID") == self.user_id]

                if not records:
                    # No records message
                    no_records_label = tk.Label(
                        tree_frame,
                        text="No loan records found yet.\nCreate a loan to see it here.",
                        font=FONTS["normal"],
                        bg=COLORS["card_bg"],
                        fg=COLORS["text_light"],
                        pady=50
                    )
                    no_records_label.pack(fill=tk.BOTH, expand=True)
                else:
                    # Insert records (only for this user)
                    for record in records:
                        # Handle old records that may not have separate Time column
                        date_val = record.get("Date", "")
                        time_val = record.get("Time", "")

                        # If Date contains time (old format), split it
                        if " " in date_val and not time_val:
                            date_parts = date_val.split(" ", 1)
                            date_val = date_parts[0]
                            time_val = date_parts[1] if len(date_parts) > 1 else ""

                        tree.insert('', tk.END, values=(
                            record["Loan Type"],
                            record["Loan Amount"],
                            record["Interest Rate"],
                            record["Term (Years)"],
                            record["Monthly Payment"],
                            record["Total Interest"],
                            date_val,
                            time_val
                        ))

                    # Pack tree and scrollbars
                    tree.grid(row=0, column=0, sticky='nsew')
                    vsb.grid(row=0, column=1, sticky='ns')
                    hsb.grid(row=1, column=0, sticky='ew')

                    tree_frame.grid_rowconfigure(0, weight=1)
                    tree_frame.grid_columnconfigure(0, weight=1)

        except FileNotFoundError:
            # No file message
            no_file_label = tk.Label(
                tree_frame,
                text="No loan records file found.\nCreate your first loan to get started.",
                font=FONTS["normal"],
                bg=COLORS["card_bg"],
                fg=COLORS["text_light"],
                pady=50
            )
            no_file_label.pack(fill=tk.BOTH, expand=True)

    def _on_mousewheel(self, event):
        """Mouse wheel scrolling for the main canvas (Windows)."""
        if self.main_canvas:
            self.main_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

