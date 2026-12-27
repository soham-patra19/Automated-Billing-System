
"""
AUTOMATED BILLING SYSTEM
Product Management Module

Features:
- Add products
- Update products
- Delete products
- Search products
- Display inventory
"""

import tkinter as tk
from tkinter import ttk, messagebox

from database import execute_query, fetch_all, fetch_one


BG_COLOR = "#0B1120"
CARD_COLOR = "#17243B"
ACCENT_COLOR = "#06B6D4"
TEXT_COLOR = "#E2E8F0"
MUTED_COLOR = "#94A3B8"


class ProductManager:

    def __init__(self, parent):

        self.parent = parent
        self.selected_product_id = None

        self.create_interface()
        self.load_products()

    # ---------------- MAIN INTERFACE ---------------- #

    def create_interface(self):

        for widget in self.parent.winfo_children():
            widget.destroy()

        header = tk.Frame(self.parent, bg=BG_COLOR)
        header.pack(fill="x", padx=30, pady=25)

        tk.Label(
            header,
            text="Product Management",
            font=("Segoe UI", 24, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Add, update, search and manage your inventory.",
            font=("Segoe UI", 10),
            fg=MUTED_COLOR,
            bg=BG_COLOR
        ).pack(anchor="w", pady=5)

        # Product form

        form = tk.Frame(
            self.parent,
            bg=CARD_COLOR,
            padx=20,
            pady=20
        )

        form.pack(fill="x", padx=30, pady=10)

        tk.Label(
            form,
            text="PRODUCT DETAILS",
            font=("Segoe UI", 12, "bold"),
            fg=ACCENT_COLOR,
            bg=CARD_COLOR
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 15))

        self.name_entry = self.create_field(
            form, "Product Name", 1, 0
        )

        self.price_entry = self.create_field(
            form, "Price (₹)", 1, 2
        )

        self.stock_entry = self.create_field(
            form, "Stock Quantity", 3, 0
        )

        self.gst_entry = self.create_field(
            form, "GST Rate (%)", 3, 2
        )

        self.gst_entry.insert(0, "0")

        # Buttons

        buttons = tk.Frame(form, bg=CARD_COLOR)
        buttons.grid(
            row=5, column=0, columnspan=4,
            sticky="w", pady=(20, 0)
        )

        self.create_button(
            buttons, "ADD PRODUCT",
            self.add_product, ACCENT_COLOR
        ).pack(side="left", padx=(0, 8))

        self.create_button(
            buttons, "UPDATE",
            self.update_product, "#2563EB"
        ).pack(side="left", padx=8)

        self.create_button(
            buttons, "DELETE",
            self.delete_product, "#DC2626"
        ).pack(side="left", padx=8)

        self.create_button(
            buttons, "CLEAR",
            self.clear_form, "#475569"
        ).pack(side="left", padx=8)

        # Search section

        search_frame = tk.Frame(
            self.parent,
            bg=BG_COLOR
        )

        search_frame.pack(fill="x", padx=30, pady=(20, 10))

        tk.Label(
            search_frame,
            text="Search Product:",
            font=("Segoe UI", 11, "bold"),
            fg=TEXT_COLOR,
            bg=BG_COLOR
        ).pack(side="left", padx=(0, 10))

        self.search_entry = tk.Entry(
            search_frame,
            font=("Segoe UI", 11),
            width=30
        )

        self.search_entry.pack(side="left", ipady=5)

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_products()
        )

        tk.Button(
            search_frame,
            text="REFRESH",
            command=self.load_products,
            bg=ACCENT_COLOR,
            fg="#020617",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=15,
            pady=7,
            cursor="hand2"
        ).pack(side="left", padx=10)

        # Product table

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
            "id", "name", "price", "stock", "gst"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=10
        )

        headings = {
            "id": "ID",
            "name": "PRODUCT NAME",
            "price": "PRICE (₹)",
            "stock": "STOCK",
            "gst": "GST (%)"
        }

        widths = {
            "id": 55,
            "name": 260,
            "price": 120,
            "stock": 100,
            "gst": 100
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
            self.select_product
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

        entry.pack(ipady=7, pady=5)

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

        if not name:
            raise ValueError("Please enter a product name.")

        try:
            price = float(self.price_entry.get())
            stock = int(self.stock_entry.get())
            gst = float(self.gst_entry.get())

        except ValueError:
            raise ValueError(
                "Enter valid numeric values for price, stock and GST."
            )

        if price < 0 or stock < 0 or gst < 0:
            raise ValueError(
                "Price, stock and GST cannot be negative."
            )

        return name, price, stock, gst

    # ---------------- ADD PRODUCT ---------------- #

    def add_product(self):

        try:

            name, price, stock, gst = self.get_form_data()

            execute_query(
                """
                INSERT INTO products
                (product_name, price, stock, gst_rate)
                VALUES (?, ?, ?, ?)
                """,
                (name, price, stock, gst)
            )

            messagebox.showinfo(
                "Success",
                "Product added successfully!"
            )

            self.clear_form()
            self.load_products()

        except ValueError as error:

            messagebox.showerror("Invalid Input", str(error))

        except Exception as error:

            messagebox.showerror("Database Error", str(error))

    # ---------------- UPDATE PRODUCT ---------------- #

    def update_product(self):

        if self.selected_product_id is None:

            messagebox.showwarning(
                "Select Product",
                "Please select a product from the table."
            )

            return

        try:

            name, price, stock, gst = self.get_form_data()

            execute_query(
                """
                UPDATE products
                SET product_name = ?,
                    price = ?,
                    stock = ?,
                    gst_rate = ?
                WHERE product_id = ?
                """,
                (
                    name, price, stock, gst,
                    self.selected_product_id
                )
            )

            messagebox.showinfo(
                "Success",
                "Product updated successfully!"
            )

            self.clear_form()
            self.load_products()

        except ValueError as error:

            messagebox.showerror("Invalid Input", str(error))

        except Exception as error:

            messagebox.showerror("Database Error", str(error))

    # ---------------- DELETE PRODUCT ---------------- #

    def delete_product(self):

        if self.selected_product_id is None:

            messagebox.showwarning(
                "Select Product",
                "Please select a product to delete."
            )

            return

        confirmed = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this product?"
        )

        if not confirmed:
            return

        try:

            execute_query(
                """
                DELETE FROM products
                WHERE product_id = ?
                """,
                (self.selected_product_id,)
            )

            messagebox.showinfo(
                "Success",
                "Product deleted successfully!"
            )

            self.clear_form()
            self.load_products()

        except Exception as error:

            messagebox.showerror("Database Error", str(error))

    # ---------------- LOAD PRODUCTS ---------------- #

    def load_products(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        search = self.search_entry.get().strip()

        try:

            products = fetch_all(
                """
                SELECT product_id, product_name,
                       price, stock, gst_rate
                FROM products
                WHERE product_name LIKE ?
                ORDER BY product_id DESC
                """,
                (f"%{search}%",)
            )

            for product in products:

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        product["product_id"],
                        product["product_name"],
                        f'{product["price"]:.2f}',
                        product["stock"],
                        product["gst_rate"]
                    )
                )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

    # ---------------- SELECT PRODUCT ---------------- #

    def select_product(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        self.selected_product_id = int(values[0])

        self.clear_entries()

        self.name_entry.insert(0, values[1])
        self.price_entry.insert(0, values[2])
        self.stock_entry.insert(0, values[3])
        self.gst_entry.insert(0, values[4])

    # ---------------- CLEAR FORM ---------------- #

    def clear_entries(self):

        for entry in (
            self.name_entry,
            self.price_entry,
            self.stock_entry,
            self.gst_entry
        ):
            entry.delete(0, tk.END)

    def clear_form(self):

        self.selected_product_id = None

        self.clear_entries()

        self.gst_entry.insert(0, "0")

        for item in self.tree.selection():
            self.tree.selection_remove(item)
