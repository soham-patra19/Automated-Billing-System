import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import uuid

from database import get_connection
from invoice import generate_invoice


class BillingManager:
    def __init__(self, parent):
        self.parent = parent
        self.cart = []
        self.products = []
        self.customers = []

        self.clear_parent()
        self.build_ui()
        self.load_data()

    def clear_parent(self):
        for widget in self.parent.winfo_children():
            widget.destroy()

    def build_ui(self):
        self.parent.configure(bg="#F4F7FB")

        heading = tk.Label(
            self.parent,
            text="Create New Bill",
            font=("Segoe UI", 22, "bold"),
            bg="#F4F7FB",
            fg="#14213D"
        )
        heading.pack(anchor="w", padx=25, pady=(20, 5))

        subtitle = tk.Label(
            self.parent,
            text="Select a customer, add products, and generate the bill.",
            font=("Segoe UI", 10),
            bg="#F4F7FB",
            fg="#64748B"
        )
        subtitle.pack(anchor="w", padx=27, pady=(0, 15))

        # Customer section
        customer_frame = tk.LabelFrame(
            self.parent,
            text=" Customer Details ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#14213D",
            padx=15,
            pady=12
        )
        customer_frame.pack(fill="x", padx=25, pady=8)

        tk.Label(
            customer_frame,
            text="Select Customer:",
            bg="white",
            font=("Segoe UI", 10)
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.customer_var = tk.StringVar()

        self.customer_combo = ttk.Combobox(
            customer_frame,
            textvariable=self.customer_var,
            state="readonly",
            width=48
        )
        self.customer_combo.grid(
            row=0, column=1, sticky="w", padx=10, pady=5
        )

        # Product section
        product_frame = tk.LabelFrame(
            self.parent,
            text=" Add Products ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#14213D",
            padx=15,
            pady=12
        )
        product_frame.pack(fill="x", padx=25, pady=8)

        tk.Label(
            product_frame,
            text="Product:",
            bg="white",
            font=("Segoe UI", 10)
        ).grid(row=0, column=0, padx=5, pady=7, sticky="w")

        self.product_var = tk.StringVar()

        self.product_combo = ttk.Combobox(
            product_frame,
            textvariable=self.product_var,
            state="readonly",
            width=48
        )
        self.product_combo.grid(
            row=0, column=1, padx=10, pady=7, sticky="w"
        )

        tk.Label(
            product_frame,
            text="Quantity:",
            bg="white",
            font=("Segoe UI", 10)
        ).grid(row=0, column=2, padx=5, pady=7)

        self.quantity_var = tk.StringVar(value="1")

        self.quantity_entry = ttk.Entry(
            product_frame,
            textvariable=self.quantity_var,
            width=10
        )
        self.quantity_entry.grid(
            row=0, column=3, padx=5, pady=7
        )

        tk.Button(
            product_frame,
            text=" + Add to Cart",
            command=self.add_to_cart,
            bg="#087E8B",
            fg="white",
            activebackground="#06636D",
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2"
        ).grid(row=0, column=4, padx=10, pady=7)

        # Shopping cart section
        cart_frame = tk.LabelFrame(
            self.parent,
            text=" Shopping Cart ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            fg="#14213D",
            padx=12,
            pady=10
        )
        cart_frame.pack(fill="both", expand=True, padx=25, pady=8)

        columns = (
            "product", "quantity", "price",
            "gst", "tax", "total"
        )

        self.cart_tree = ttk.Treeview(
            cart_frame,
            columns=columns,
            show="headings",
            height=8
        )

        headings = {
            "product": "Product",
            "quantity": "Quantity",
            "price": "Unit Price (₹)",
            "gst": "GST (%)",
            "tax": "GST Amount (₹)",
            "total": "Total (₹)"
        }

        widths = {
            "product": 210,
            "quantity": 85,
            "price": 120,
            "gst": 80,
            "tax": 120,
            "total": 120
        }

        for column in columns:
            self.cart_tree.heading(
                column,
                text=headings[column]
            )
            self.cart_tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.cart_tree.pack(
            fill="both", expand=True, padx=5, pady=5
        )

        tk.Button(
            cart_frame,
            text="Remove Selected Item",
            command=self.remove_selected,
            bg="#D62828",
            fg="white",
            activebackground="#A61E1E",
            activeforeground="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        ).pack(anchor="e", padx=5, pady=5)

        # Bill summary section
        summary_frame = tk.Frame(
            self.parent,
            bg="#F4F7FB"
        )
        summary_frame.pack(
            fill="x", padx=25, pady=(5, 20)
        )

        self.subtotal_label = tk.Label(
            summary_frame,
            text="Subtotal: ₹0.00",
            font=("Segoe UI", 11, "bold"),
            bg="#F4F7FB",
            fg="#14213D"
        )
        self.subtotal_label.grid(
            row=0, column=0, sticky="w", padx=5, pady=4
        )

        self.tax_label = tk.Label(
            summary_frame,
            text="GST: ₹0.00",
            font=("Segoe UI", 11, "bold"),
            bg="#F4F7FB",
            fg="#14213D"
        )
        self.tax_label.grid(
            row=1, column=0, sticky="w", padx=5, pady=4
        )

        tk.Label(
            summary_frame,
            text="Discount (₹):",
            font=("Segoe UI", 10),
            bg="#F4F7FB"
        ).grid(
            row=0, column=1, padx=(35, 5), pady=4
        )

        self.discount_var = tk.StringVar(value="0")

        self.discount_entry = ttk.Entry(
            summary_frame,
            textvariable=self.discount_var,
            width=12
        )
        self.discount_entry.grid(
            row=0, column=2, padx=5, pady=4
        )

        self.discount_entry.bind(
            "<KeyRelease>",
            lambda event: self.update_totals()
        )

        self.grand_total_label = tk.Label(
            summary_frame,
            text="Grand Total: ₹0.00",
            font=("Segoe UI", 16, "bold"),
            bg="#F4F7FB",
            fg="#087E8B"
        )
        self.grand_total_label.grid(
            row=1, column=1, columnspan=2,
            sticky="w", padx=(35, 5), pady=8
        )

        tk.Button(
            summary_frame,
            text="SAVE BILL",
            command=self.save_bill,
            bg="#14213D",
            fg="white",
            activebackground="#243B64",
            activeforeground="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=25,
            pady=10,
            cursor="hand2"
        ).grid(
            row=0, column=3, rowspan=2,
            padx=25, pady=5
        )

    # Load products and customers from database
    def get_database_data(self):
        connection = get_connection()

        try:
            connection.row_factory = __import__("sqlite3").Row

            products = connection.execute(
                """
                SELECT product_id, product_name, price, stock, gst_rate
                FROM products
                ORDER BY product_name
                """
            ).fetchall()

            customers = connection.execute(
                """
                SELECT customer_id, customer_name, phone
                FROM customers
                ORDER BY customer_name
                """
            ).fetchall()

            return products, customers

        finally:
            connection.close()

    def load_data(self):
        try:
            self.products, self.customers = (
                self.get_database_data()
            )

            self.product_lookup = {}
            product_options = []

            for product in self.products:
                label = (
                    f"{product['product_name']} | "
                    f"Stock: {product['stock']} | "
                    f"₹{product['price']:.2f}"
                )

                product_options.append(label)
                self.product_lookup[label] = product

            self.product_combo["values"] = product_options

            self.customer_lookup = {
                "Walk-in Customer": None
            }

            customer_options = ["Walk-in Customer"]

            for customer in self.customers:
                label = (
                    f"{customer['customer_name']} "
                    f"(ID: {customer['customer_id']})"
                )

                customer_options.append(label)
                self.customer_lookup[label] = customer

            self.customer_combo["values"] = customer_options
            self.customer_combo.current(0)

            if product_options:
                self.product_combo.current(0)

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Could not load billing data:\n{error}"
            )

    # Add product to shopping cart
    def add_to_cart(self):
        selected = self.product_var.get()

        if not selected or selected not in self.product_lookup:
            messagebox.showwarning(
                "Select Product",
                "Please select a product first."
            )
            return

        try:
            quantity = int(self.quantity_var.get())

            if quantity <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Invalid Quantity",
                "Enter a whole number greater than zero."
            )
            return

        product = self.product_lookup[selected]
        product_id = product["product_id"]

        already_added = sum(
            item["quantity"]
            for item in self.cart
            if item["product_id"] == product_id
        )

        if already_added + quantity > product["stock"]:
            messagebox.showwarning(
                "Insufficient Stock",
                f"Available stock for {product['product_name']} "
                f"is {product['stock']}."
            )
            return

        existing = next(
            (
                item for item in self.cart
                if item["product_id"] == product_id
            ),
            None
        )

        if existing:
            existing["quantity"] += quantity

        else:
            self.cart.append({
                "product_id": product_id,
                "product_name": product["product_name"],
                "quantity": quantity,
                "unit_price": float(product["price"]),
                "gst_rate": float(product["gst_rate"])
            })

        self.quantity_var.set("1")
        self.refresh_cart()

    # Remove selected product
    def remove_selected(self):
        selection = self.cart_tree.selection()

        if not selection:
            messagebox.showinfo(
                "Select Item",
                "Please select an item to remove."
            )
            return

        index = int(selection[0])

        if 0 <= index < len(self.cart):
            self.cart.pop(index)

        self.refresh_cart()

    # Calculate subtotal, GST, discount and total
    def calculate_totals(self):
        subtotal = sum(
            item["unit_price"] * item["quantity"]
            for item in self.cart
        )

        tax = sum(
            item["unit_price"] * item["quantity"]
            * item["gst_rate"] / 100
            for item in self.cart
        )

        try:
            discount = float(self.discount_var.get() or 0)

            if discount < 0:
                raise ValueError

        except ValueError:
            discount = 0

        grand_total = subtotal + tax - discount

        return subtotal, tax, discount, grand_total

    # Refresh shopping cart display
    def refresh_cart(self):
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)

        for index, item in enumerate(self.cart):
            taxable_value = (
                item["unit_price"] * item["quantity"]
            )

            tax = (
                taxable_value * item["gst_rate"] / 100
            )

            total = taxable_value + tax

            self.cart_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    item["product_name"],
                    item["quantity"],
                    f"{item['unit_price']:.2f}",
                    f"{item['gst_rate']:.2f}",
                    f"{tax:.2f}",
                    f"{total:.2f}"
                )
            )

        self.update_totals()

    # Update bill summary
    def update_totals(self):
        subtotal, tax, discount, grand_total = (
            self.calculate_totals()
        )

        self.subtotal_label.config(
            text=f"Subtotal: ₹{subtotal:.2f}"
        )

        self.tax_label.config(
            text=f"GST: ₹{tax:.2f}"
        )

        if discount > subtotal + tax:
            self.grand_total_label.config(
                text="Grand Total: Invalid discount",
                fg="#D62828"
            )

        else:
            self.grand_total_label.config(
                text=f"Grand Total: ₹{grand_total:.2f}",
                fg="#087E8B"
            )

    # Save bill to database and generate PDF
    def save_bill(self):
        if not self.cart:
            messagebox.showwarning(
                "Empty Cart",
                "Add at least one product before saving."
            )
            return

        customer_selection = self.customer_var.get()
        customer = self.customer_lookup.get(customer_selection)

        customer_id = (
            customer["customer_id"] if customer else None
        )

        subtotal, tax, discount, grand_total = (
            self.calculate_totals()
        )

        if discount > subtotal + tax:
            messagebox.showwarning(
                "Invalid Discount",
                "Discount cannot be greater than the bill total."
            )
            return

        invoice_number = (
            "INV-" + datetime.now().strftime("%Y%m%d-%H%M%S")
            + "-" + uuid.uuid4().hex[:6].upper()
        )

        bill_date = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        connection = get_connection()

        try:
            # Start database transaction
            connection.execute("BEGIN IMMEDIATE")

            # Verify available stock
            for item in self.cart:
                product = connection.execute(
                    """
                    SELECT stock
                    FROM products
                    WHERE product_id = ?
                    """,
                    (item["product_id"],)
                ).fetchone()

                if product is None:
                    raise ValueError(
                        f"Product '{item['product_name']}' "
                        "no longer exists."
                    )

                if product[0] < item["quantity"]:
                    raise ValueError(
                        f"Insufficient stock for "
                        f"{item['product_name']}. "
                        f"Available: {product[0]}."
                    )

            # Insert bill record
            cursor = connection.execute(
                """
                INSERT INTO bills (
                    invoice_number,
                    customer_id,
                    bill_date,
                    subtotal,
                    discount,
                    tax_amount,
                    grand_total
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    invoice_number,
                    customer_id,
                    bill_date,
                    subtotal,
                    discount,
                    tax,
                    grand_total
                )
            )

            bill_id = cursor.lastrowid

            # Insert bill items and reduce stock
            for item in self.cart:
                taxable_value = (
                    item["unit_price"] * item["quantity"]
                )

                item_tax = (
                    taxable_value * item["gst_rate"] / 100
                )

                item_total = taxable_value + item_tax

                connection.execute(
                    """
                    INSERT INTO bill_items (
                        bill_id,
                        product_id,
                        product_name,
                        quantity,
                        unit_price,
                        gst_rate,
                        tax_amount,
                        total
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        bill_id,
                        item["product_id"],
                        item["product_name"],
                        item["quantity"],
                        item["unit_price"],
                        item["gst_rate"],
                        item_tax,
                        item_total
                    )
                )

                connection.execute(
                    """
                    UPDATE products
                    SET stock = stock - ?
                    WHERE product_id = ?
                    """,
                    (
                        item["quantity"],
                        item["product_id"]
                    )
                )

            # Commit database transaction
            connection.commit()

        except Exception as error:
            connection.rollback()

            messagebox.showerror(
                "Could Not Save Bill",
                f"The bill was not saved:\n{error}"
            )

            return

        finally:
            connection.close()

        # Generate PDF invoice after successful database save
        try:
            pdf_path = generate_invoice(bill_id)

            messagebox.showinfo(
                "Bill Saved Successfully",
                f"Your bill has been saved!\n\n"
                f"Invoice Number: {invoice_number}\n"
                f"Grand Total: ₹{grand_total:.2f}\n\n"
                f"PDF Invoice Generated:\n{pdf_path}"
            )

        except Exception as pdf_error:
            messagebox.showwarning(
                "Bill Saved - PDF Error",
                f"The bill was saved successfully.\n"
                f"However, PDF generation failed:\n{pdf_error}"
            )

        # Reset billing screen
        self.cart.clear()
        self.discount_var.set("0")
        self.refresh_cart()
        self.load_data()
