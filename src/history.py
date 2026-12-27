
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from database import get_connection
from invoice import generate_invoice


class HistoryManager:
    def __init__(self, parent):
        self.parent = parent
        self.clear_parent()
        self.build_ui()
        self.load_bills()

    def clear_parent(self):
        for widget in self.parent.winfo_children():
            widget.destroy()

    def build_ui(self):
        self.parent.configure(bg="#F4F7FB")

        tk.Label(
            self.parent,
            text="Sales History",
            font=("Segoe UI", 22, "bold"),
            bg="#F4F7FB",
            fg="#14213D"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            self.parent,
            text="View and manage your previous transactions.",
            font=("Segoe UI", 10),
            bg="#F4F7FB",
            fg="#64748B"
        ).pack(anchor="w", padx=27, pady=(0, 15))

        search_frame = tk.Frame(
            self.parent,
            bg="white",
            padx=15,
            pady=15
        )
        search_frame.pack(fill="x", padx=25, pady=8)

        tk.Label(
            search_frame,
            text="Search Invoice / Customer:",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#14213D"
        ).pack(side="left", padx=5)

        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=35
        )
        self.search_entry.pack(side="left", padx=10)
        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_bills()
        )

        tk.Button(
            search_frame,
            text="Search",
            command=self.load_bills,
            bg="#087E8B",
            fg="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=7,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="Refresh",
            command=self.refresh,
            bg="#14213D",
            fg="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=15,
            pady=7,
            cursor="hand2"
        ).pack(side="left", padx=5)

        table_frame = tk.Frame(
            self.parent,
            bg="white",
            padx=12,
            pady=12
        )
        table_frame.pack(
            fill="both", expand=True, padx=25, pady=8
        )

        columns = (
            "bill_id",
            "invoice",
            "customer",
            "date",
            "subtotal",
            "tax",
            "discount",
            "total"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=13
        )

        headings = {
            "bill_id": "Bill ID",
            "invoice": "Invoice Number",
            "customer": "Customer",
            "date": "Date",
            "subtotal": "Subtotal (₹)",
            "tax": "GST (₹)",
            "discount": "Discount (₹)",
            "total": "Grand Total (₹)"
        }

        widths = {
            "bill_id": 55,
            "invoice": 170,
            "customer": 135,
            "date": 145,
            "subtotal": 95,
            "tax": 85,
            "discount": 95,
            "total": 115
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
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

        self.tree.bind(
            "<Double-1>",
            lambda event: self.view_bill()
        )

        button_frame = tk.Frame(
            self.parent,
            bg="#F4F7FB"
        )
        button_frame.pack(
            fill="x", padx=25, pady=(5, 20)
        )

        tk.Button(
            button_frame,
            text="View Bill Details",
            command=self.view_bill,
            bg="#087E8B",
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=18,
            pady=9,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Generate PDF Invoice",
            command=self.generate_pdf,
            bg="#14213D",
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=18,
            pady=9,
            cursor="hand2"
        ).pack(side="left", padx=5)

    def load_bills(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        search_text = self.search_var.get().strip()

        connection = get_connection()

        try:
            connection.row_factory = sqlite3.Row

            query = """
                SELECT
                    b.bill_id,
                    b.invoice_number,
                    COALESCE(c.customer_name, 'Walk-in Customer')
                        AS customer_name,
                    b.bill_date,
                    b.subtotal,
                    b.tax_amount,
                    b.discount,
                    b.grand_total
                FROM bills b
                LEFT JOIN customers c
                    ON b.customer_id = c.customer_id
            """

            parameters = ()

            if search_text:
                query += """
                    WHERE b.invoice_number LIKE ?
                    OR c.customer_name LIKE ?
                """
                search_pattern = f"%{search_text}%"
                parameters = (
                    search_pattern,
                    search_pattern
                )

            query += " ORDER BY b.bill_id DESC"

            bills = connection.execute(
                query,
                parameters
            ).fetchall()

            for bill in bills:
                self.tree.insert(
                    "",
                    "end",
                    iid=str(bill["bill_id"]),
                    values=(
                        bill["bill_id"],
                        bill["invoice_number"],
                        bill["customer_name"],
                        bill["bill_date"],
                        f"{bill['subtotal']:.2f}",
                        f"{bill['tax_amount']:.2f}",
                        f"{bill['discount']:.2f}",
                        f"{bill['grand_total']:.2f}"
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Could not load sales history:\n{error}"
            )

        finally:
            connection.close()

    def get_selected_bill_id(self):
        selection = self.tree.selection()

        if not selection:
            messagebox.showwarning(
                "Select Bill",
                "Please select a bill first."
            )
            return None

        return int(selection[0])

    def view_bill(self):
        bill_id = self.get_selected_bill_id()

        if bill_id is None:
            return

        connection = get_connection()

        try:
            connection.row_factory = sqlite3.Row

            bill = connection.execute(
                """
                SELECT
                    b.*,
                    COALESCE(c.customer_name, 'Walk-in Customer')
                        AS customer_name,
                    c.phone,
                    c.email
                FROM bills b
                LEFT JOIN customers c
                    ON b.customer_id = c.customer_id
                WHERE b.bill_id = ?
                """,
                (bill_id,)
            ).fetchone()

            items = connection.execute(
                """
                SELECT
                    product_name,
                    quantity,
                    unit_price,
                    gst_rate,
                    tax_amount,
                    total
                FROM bill_items
                WHERE bill_id = ?
                ORDER BY item_id
                """,
                (bill_id,)
            ).fetchall()

            if bill is None:
                messagebox.showerror(
                    "Not Found",
                    "The selected bill could not be found."
                )
                return

            details = tk.Toplevel(self.parent)
            details.title("Bill Details")
            details.geometry("750x520")
            details.configure(bg="#F4F7FB")
            details.transient(self.parent.winfo_toplevel())

            tk.Label(
                details,
                text="INVOICE DETAILS",
                font=("Segoe UI", 18, "bold"),
                bg="#F4F7FB",
                fg="#14213D"
            ).pack(pady=15)

            info = (
                f"Invoice: {bill['invoice_number']}\n"
                f"Date: {bill['bill_date']}\n"
                f"Customer: {bill['customer_name']}\n"
                f"Phone: {bill['phone'] or 'N/A'}\n"
                f"Email: {bill['email'] or 'N/A'}"
            )

            tk.Label(
                details,
                text=info,
                justify="left",
                anchor="w",
                font=("Segoe UI", 10),
                bg="white",
                fg="#14213D",
                padx=15,
                pady=12
            ).pack(fill="x", padx=20, pady=8)

            columns = (
                "product",
                "quantity",
                "price",
                "gst",
                "tax",
                "total"
            )

            item_tree = ttk.Treeview(
                details,
                columns=columns,
                show="headings",
                height=8
            )

            labels = {
                "product": "Product",
                "quantity": "Quantity",
                "price": "Price",
                "gst": "GST %",
                "tax": "GST Amount",
                "total": "Total"
            }

            for column in columns:
                item_tree.heading(
                    column,
                    text=labels[column]
                )
                item_tree.column(
                    column,
                    width=110,
                    anchor="center"
                )

            for item in items:
                item_tree.insert(
                    "",
                    "end",
                    values=(
                        item["product_name"],
                        item["quantity"],
                        f"₹{item['unit_price']:.2f}",
                        f"{item['gst_rate']:.2f}",
                        f"₹{item['tax_amount']:.2f}",
                        f"₹{item['total']:.2f}"
                    )
                )

            item_tree.pack(
                fill="both",
                expand=True,
                padx=20,
                pady=10
            )

            summary = (
                f"Subtotal: ₹{bill['subtotal']:.2f}     "
                f"GST: ₹{bill['tax_amount']:.2f}\n"
                f"Discount: ₹{bill['discount']:.2f}     "
                f"Grand Total: ₹{bill['grand_total']:.2f}"
            )

            tk.Label(
                details,
                text=summary,
                font=("Segoe UI", 11, "bold"),
                bg="#F4F7FB",
                fg="#087E8B",
                justify="left"
            ).pack(anchor="w", padx=22, pady=10)

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Could not display bill details:\n{error}"
            )

        finally:
            connection.close()

    def generate_pdf(self):
        bill_id = self.get_selected_bill_id()

        if bill_id is None:
            return

        try:
            pdf_path = generate_invoice(bill_id)

            messagebox.showinfo(
                "PDF Generated",
                f"Invoice PDF generated successfully!\n\n"
                f"Saved at:\n{pdf_path}"
            )

        except Exception as error:
            messagebox.showerror(
                "PDF Error",
                f"Could not generate PDF:\n{error}"
            )

    def refresh(self):
        self.search_var.set("")
        self.load_bills()
