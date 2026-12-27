
"""
AUTOMATED BILLING SYSTEM
Customer Management Module

Features:
- Register customers
- Update customer details
- Delete customers
- Search customers
- Display customer records
"""

import tkinter as tk
from tkinter import ttk, messagebox

from database import execute_query, fetch_all, fetch_one


BG_COLOR = "#0B1120"
CARD_COLOR = "#17243B"
ACCENT_COLOR = "#06B6D4"
TEXT_COLOR = "#E2E8F0"
MUTED_COLOR = "#94A3B8"


class CustomerManager:

    def __init__(self, parent):

        self.parent = parent
        self.selected_customer_id = None

        self.create_interface()
        self.load_customers()

    # ---------------- MAIN INTERFACE ---------------- #

    def create_interface(self):

        for widget in self.parent.winfo_children():
            widget.destroy()

        header = tk.Frame(self.parent, bg=BG_COLOR)
        header.pack(fill="x", padx=30, pady=25)

        tk.Label(
            header,
            text="Customer Management",
            font=("Segoe UI", 24, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Register, update and manage customer information.",
            font=("Segoe UI", 10),
            fg=MUTED_COLOR,
            bg=BG_COLOR
        ).pack(anchor="w", pady=5)

        # Customer form

        form = tk.Frame(
            self.parent,
            bg=CARD_COLOR,
            padx=20,
            pady=20
        )

        form.pack(fill="x", padx=30, pady=10)

        tk.Label(
            form,
            text="CUSTOMER DETAILS",
            font=("Segoe UI", 12, "bold"),
            fg=ACCENT_COLOR,
            bg=CARD_COLOR
        ).grid(
            row=0, column=0,
            columnspan=4,
            sticky="w",
            pady=(0, 15)
        )

        self.name_entry = self.create_field(
            form, "Customer Name", 1, 0
        )

        self.phone_entry = self.create_field(
            form, "Phone Number", 1, 2
        )

        self.email_entry = self.create_field(
            form, "Email Address", 3, 0
        )

        self.address_entry = self.create_field(
            form, "Address", 3, 2
        )

        # Buttons

        buttons = tk.Frame(form, bg=CARD_COLOR)

        buttons.grid(
            row=5,
            column=0,
            columnspan=4,
            sticky="w",
            pady=(20, 0)
        )

        self.create_button(
            buttons, "ADD CUSTOMER",
            self.add_customer, ACCENT_COLOR
        ).pack(side="left", padx=(0, 8))

        self.create_button(
            buttons, "UPDATE",
            self.update_customer, "#2563EB"
        ).pack(side="left", padx=8)

        self.create_button(
            buttons, "DELETE",
            self.delete_customer, "#DC2626"
        ).pack(side="left", padx=8)

        self.create_button(
            buttons, "CLEAR",
            self.clear_form, "#475569"
        ).pack(side="left", padx=8)

        # Search

        search_frame = tk.Frame(
            self.parent,
            bg=BG_COLOR
        )

        search_frame.pack(
            fill="x",
            padx=30,
            pady=(20, 10)
        )

        tk.Label(
            search_frame,
            text="Search Customer:",
            font=("Segoe UI", 11, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR
        ).pack(side="left", padx=(0, 10))

        self.search_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 11),
            width=30
        )

        self.search_entry.pack(
            side="left",
            ipady=5
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_customers()
        )

        tk.Button(
            search_frame,
            text="REFRESH",
            command=self.load_customers,
            bg=ACCENT_COLOR,
            fg="#020617",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=15,
            pady=7,
            cursor="hand2"
        ).pack(side="left", padx=10)

        # Customer table

        table_frame = tk.Frame(
            self.parent,
            bg=CARD_COLOR
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(5, 25)
        )

        columns = (
            "id", "name", "phone", "email", "address"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        headings = {
            "id": "ID",
            "name": "CUSTOMER NAME",
            "phone": "PHONE",
            "email": "EMAIL",
            "address": "ADDRESS"
        }

        widths = {
            "id": 50,
            "name": 160,
            "phone": 120,
            "email": 180,
            "address": 180
        }

        for column in columns:

            self.tree.heading(
                column,
                text=headings[column]
            )

            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        scrollbar.pack(
            side="right",
            fill="y",
            pady=10
        )

        self.tree.bind(
            "<<TreeviewSelect>>",
            self.select_customer
        )

    # ---------------- FORM HELPERS ---------------- #

    def create_field(self, parent, label, row, column):

        container = tk.Frame(
            parent,
            bg=CARD_COLOR
        )

        container.grid(
            row=row,
            column=column,
            padx=(0, 25),
            pady=8,
            sticky="w"
        )

        tk.Label(
            container,
            text=label,
            font=("Segoe UI", 10),
            fg=MUTED_COLOR,
            bg=CARD_COLOR
        ).pack(anchor="w")

        entry = tk.Entry(
            container,
            font=("Segoe UI", 11),
            width=27,
            bg="#0F172A",
            fg=TEXT_COLOR,
            insertbackground="white",
            relief="flat"
        )

        entry.pack(
            ipady=7,
            pady=5
        )

        return entry

    def create_button(self, parent, text, command, color):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2"
        )

    # ---------------- VALIDATION ---------------- #

    def get_form_data(self):

        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        address = self.address_entry.get().strip()

        if not name:
            raise ValueError("Customer name is required.")

        if phone and (
            not phone.isdigit() or len(phone) != 10
        ):
            raise ValueError(
                "Enter a valid 10-digit phone number."
            )

        if email and (
            "@" not in email or "." not in email.split("@")[-1]
        ):
            raise ValueError(
                "Enter a valid email address."
            )

        return name, phone, email, address

    # ---------------- ADD CUSTOMER ---------------- #

    def add_customer(self):

        try:

            name, phone, email, address = self.get_form_data()

            execute_query(
                """
                INSERT INTO customers
                (customer_name, phone, email, address)
                VALUES (?, ?, ?, ?)
                """,
                (name, phone, email, address)
            )

            messagebox.showinfo(
                "Success",
                "Customer registered successfully!"
            )

            self.clear_form()
            self.load_customers()

        except ValueError as error:

            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- UPDATE CUSTOMER ---------------- #

    def update_customer(self):

        if self.selected_customer_id is None:

            messagebox.showwarning(
                "Select Customer",
                "Please select a customer from the table."
            )

            return

        try:

            name, phone, email, address = self.get_form_data()

            execute_query(
                """
                UPDATE customers
                SET customer_name = ?,
                    phone = ?,
                    email = ?,
                    address = ?
                WHERE customer_id = ?
                """,
                (
                    name,
                    phone,
                    email,
                    address,
                    self.selected_customer_id
                )
            )

            messagebox.showinfo(
                "Success",
                "Customer updated successfully!"
            )

            self.clear_form()
            self.load_customers()

        except ValueError as error:

            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- DELETE CUSTOMER ---------------- #

    def delete_customer(self):

        if self.selected_customer_id is None:

            messagebox.showwarning(
                "Select Customer",
                "Please select a customer to delete."
            )

            return

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this customer?"
        )

        if not confirmed:
            return

        try:

            execute_query(
                """
                DELETE FROM customers
                WHERE customer_id = ?
                """,
                (self.selected_customer_id,)
            )

            messagebox.showinfo(
                "Success",
                "Customer deleted successfully!"
            )

            self.clear_form()
            self.load_customers()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- LOAD CUSTOMERS ---------------- #

    def load_customers(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.search_entry.get().strip()

        try:

            customers = fetch_all(
                """
                SELECT customer_id, customer_name,
                       phone, email, address
                FROM customers
                WHERE customer_name LIKE ?
                   OR phone LIKE ?
                   OR email LIKE ?
                ORDER BY customer_id DESC
                """,
                (
                    f"%{search}%",
                    f"%{search}%",
                    f"%{search}%"
                )
            )

            for customer in customers:

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        customer["customer_id"],
                        customer["customer_name"],
                        customer["phone"] or "",
                        customer["email"] or "",
                        customer["address"] or ""
                    )
                )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- SELECT CUSTOMER ---------------- #

    def select_customer(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        self.selected_customer_id = int(values[0])

        self.clear_entries()

        self.name_entry.insert(0, values[1])
        self.phone_entry.insert(0, values[2])
        self.email_entry.insert(0, values[3])
        self.address_entry.insert(0, values[4])

    # ---------------- CLEAR FORM ---------------- #

    def clear_entries(self):

        for entry in (
            self.name_entry,
            self.phone_entry,
            self.email_entry,
            self.address_entry
        ):
            entry.delete(0, tk.END)

    def clear_form(self):

        self.selected_customer_id = None

        self.clear_entries()

        for item in self.tree.selection():
            self.tree.selection_remove(item)
