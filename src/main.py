
"""
AUTOMATED BILLING SYSTEM
Main Application Module

Developed using Python, Tkinter and SQLite.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from database import initialize_database, fetch_one
from products import ProductManager
from customers import CustomerManager
from billing import BillingManager
from history import HistoryManager

# ---------------- APPLICATION COLORS ---------------- #

BG_COLOR = "#0B1120"
SIDEBAR_COLOR = "#111C32"
CARD_COLOR = "#17243B"
ACCENT_COLOR = "#06B6D4"
TEXT_COLOR = "#E2E8F0"
MUTED_COLOR = "#94A3B8"


# ---------------- MAIN APPLICATION ---------------- #

class AutomatedBillingSystem:

    def __init__(self, root):

        self.root = root

        self.root.title("Automated Billing System")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)
        self.root.configure(bg=BG_COLOR)

        self.setup_styles()
        self.create_sidebar()
        self.create_main_area()
        self.show_dashboard()

    # ---------------- STYLES ---------------- #

    def setup_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=CARD_COLOR,
            foreground=TEXT_COLOR,
            fieldbackground=CARD_COLOR,
            rowheight=30,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background=SIDEBAR_COLOR,
            foreground=TEXT_COLOR,
            font=("Segoe UI", 10, "bold")
        )

    # ---------------- SIDEBAR ---------------- #

    def create_sidebar(self):

        self.sidebar = tk.Frame(
            self.root,
            bg=SIDEBAR_COLOR,
            width=230
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        logo = tk.Label(
            self.sidebar,
            text="AB SYSTEM",
            font=("Segoe UI", 21, "bold"),
            fg=ACCENT_COLOR,
            bg=SIDEBAR_COLOR
        )

        logo.pack(pady=(35, 5))

        subtitle = tk.Label(
            self.sidebar,
            text="AUTOMATED BILLING",
            font=("Segoe UI", 9),
            fg=MUTED_COLOR,
            bg=SIDEBAR_COLOR
        )

        subtitle.pack(pady=(0, 35))

        self.create_nav_button(
            "Dashboard",
            self.show_dashboard
        )

        self.create_nav_button(
            "Products",
            self.show_products
        )

        self.create_nav_button(
            "Customers",
            self.show_customers
        )

        self.create_nav_button(
            "New Bill",
            self.show_billing
        )

        self.create_nav_button(
            "Sales History",
            self.show_history
        )

        footer = tk.Label(
            self.sidebar,
            text="Version 1.0.0",
            fg=MUTED_COLOR,
            bg=SIDEBAR_COLOR,
            font=("Segoe UI", 9)
        )

        footer.pack(side="bottom", pady=20)

    def create_nav_button(self, text, command):

        button = tk.Button(
            self.sidebar,
            text="   " + text,
            command=command,
            font=("Segoe UI", 11),
            fg=TEXT_COLOR,
            bg=SIDEBAR_COLOR,
            activebackground=ACCENT_COLOR,
            activeforeground="white",
            relief="flat",
            anchor="w",
            padx=15,
            pady=13,
            cursor="hand2"
        )

        button.pack(fill="x", padx=10, pady=3)

    # ---------------- MAIN AREA ---------------- #

    def create_main_area(self):

        self.main_area = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

    def clear_main_area(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

    # ---------------- PAGE HEADER ---------------- #

    def create_header(self, title, description):

        header = tk.Frame(
            self.main_area,
            bg=BG_COLOR
        )

        header.pack(
            fill="x",
            padx=35,
            pady=(30, 20)
        )

        tk.Label(
            header,
            text=title,
            font=("Segoe UI", 25, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR
        ).pack(anchor="w")

        tk.Label(
            header,
            text=description,
            font=("Segoe UI", 10),
            fg=MUTED_COLOR,
            bg=BG_COLOR
        ).pack(anchor="w", pady=5)

    # ---------------- DASHBOARD ---------------- #

    def get_count(self, table_name):

        allowed_tables = {"products", "customers", "bills"}

        if table_name not in allowed_tables:
            return 0

        result = fetch_one(
            f"SELECT COUNT(*) AS total FROM {table_name}"
        )

        return result["total"] if result else 0

    def create_stat_card(self, parent, title, value, color):

        card = tk.Frame(
            parent,
            bg=CARD_COLOR,
            padx=20,
            pady=20
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=8
        )

        tk.Label(
            card,
            text=title,
            font=("Segoe UI", 11),
            fg=MUTED_COLOR,
            bg=CARD_COLOR
        ).pack(anchor="w")

        tk.Label(
            card,
            text=str(value),
            font=("Segoe UI", 27, "bold"),
            fg=color,
            bg=CARD_COLOR
        ).pack(anchor="w", pady=(12, 0))

    def show_dashboard(self):

        self.clear_main_area()

        self.create_header(
            "Dashboard",
            "Welcome to your Automated Billing System."
        )

        stats = tk.Frame(
            self.main_area,
            bg=BG_COLOR
        )

        stats.pack(fill="x", padx=27, pady=15)

        self.create_stat_card(
            stats,
            "TOTAL PRODUCTS",
            self.get_count("products"),
            ACCENT_COLOR
        )

        self.create_stat_card(
            stats,
            "TOTAL CUSTOMERS",
            self.get_count("customers"),
            "#A78BFA"
        )

        self.create_stat_card(
            stats,
            "TOTAL BILLS",
            self.get_count("bills"),
            "#34D399"
        )

        # Welcome panel

        welcome = tk.Frame(
            self.main_area,
            bg=CARD_COLOR,
            padx=25,
            pady=25
        )

        welcome.pack(
            fill="x",
            padx=35,
            pady=30
        )

        tk.Label(
            welcome,
            text="Welcome to AB System",
            font=("Segoe UI", 19, "bold"),
            fg=TEXT_COLOR,
            bg=CARD_COLOR
        ).pack(anchor="w")

        tk.Label(
            welcome,
            text=(
                "Manage products, customers and billing "
                "from one centralized application."
            ),
            font=("Segoe UI", 11),
            fg=MUTED_COLOR,
            bg=CARD_COLOR,
            wraplength=650,
            justify="left"
        ).pack(anchor="w", pady=12)

        tk.Button(
            welcome,
            text="CREATE NEW BILL",
            command=self.show_billing,
            bg=ACCENT_COLOR,
            fg="#020617",
            activebackground="#0891B2",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(anchor="w", pady=8)

        # Database status

        status = tk.Label(
            self.main_area,
            text="● Database connected | SQLite",
            font=("Segoe UI", 10),
            fg="#34D399",
            bg=BG_COLOR
        )

        status.pack(anchor="w", padx=40, pady=10)

    # ---------------- OTHER PAGES ---------------- #

    def show_placeholder(self, title, description):

        self.clear_main_area()

        self.create_header(title, description)

        panel = tk.Frame(
            self.main_area,
            bg=CARD_COLOR,
            padx=25,
            pady=35
        )

        panel.pack(
            fill="x",
            padx=35,
            pady=20
        )

        tk.Label(
            panel,
            text=title + " Module",
            font=("Segoe UI", 19, "bold"),
            fg=TEXT_COLOR,
            bg=CARD_COLOR
        ).pack(anchor="w")

        tk.Label(
            panel,
            text="This module will be implemented in the next development steps.",
            font=("Segoe UI", 11),
            fg=MUTED_COLOR,
            bg=CARD_COLOR,
            wraplength=650
        ).pack(anchor="w", pady=12)

            def show_products(self):                ProductManager(self.main_area)

    def show_customers(self):
        CustomerManager(self.main_area)

    def show_billing(self):
        BillingManager(self.main_area)

    def show_history(self):
        HistoryManager(self.main_area)

   def show_customers(self):

    CustomerManager(self.main_area)

   def show_billing(self):
    BillingManager(self.main_area)

        self.show_placeholder(
            "New Bill",
            "Create and manage customer invoices."
        )

    def show_history(self):
    HistoryManager(self.main_area)


# ---------------- APPLICATION ENTRY POINT ---------------- #

def main():

    try:
        initialize_database()

        root = tk.Tk()

        app = AutomatedBillingSystem(root)

        root.mainloop()

    except Exception as error:

        messagebox.showerror(
            "Application Error",
            str(error)
        )


if __name__ == "__main__":
    main()
