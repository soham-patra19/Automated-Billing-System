
import os
import sqlite3
from pathlib import Path
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from database import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent
INVOICE_DIR = BASE_DIR / "invoices"


def generate_invoice(bill_id):
    """
    Generate a PDF invoice for an existing bill.
    Returns the generated PDF file path.
    """

    connection = get_connection()

    try:
        connection.row_factory = sqlite3.Row

        bill = connection.execute(
            """
            SELECT
                b.*,
                c.customer_name,
                c.phone,
                c.email,
                c.address
            FROM bills b
            LEFT JOIN customers c
                ON b.customer_id = c.customer_id
            WHERE b.bill_id = ?
            """,
            (bill_id,)
        ).fetchone()

        if bill is None:
            raise ValueError("Bill not found.")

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

        if not items:
            raise ValueError("No products found in this bill.")

    finally:
        connection.close()

    INVOICE_DIR.mkdir(parents=True, exist_ok=True)

    safe_invoice_number = "".join(
        character if character.isalnum() or character in "-_"
        else "_"
        for character in bill["invoice_number"]
    )

    pdf_path = INVOICE_DIR / f"{safe_invoice_number}.pdf"

    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=35,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        fontSize=24,
        textColor=colors.HexColor("#14213D"),
        alignment=TA_CENTER,
        spaceAfter=5
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER
    )

    normal_style = ParagraphStyle(
        "InvoiceNormal",
        parent=styles["Normal"],
        fontSize=9,
        leading=14
    )

    right_style = ParagraphStyle(
        "RightText",
        parent=normal_style,
        alignment=TA_RIGHT
    )

    story = []

    # Header
    story.append(Paragraph("AUTOMATED BILLING SYSTEM", title_style))
    story.append(
        Paragraph("SALES INVOICE", subtitle_style)
    )
    story.append(Spacer(1, 20))

    # Invoice details
    invoice_data = [
        [
            Paragraph(
                f"<b>Invoice Number:</b> {bill['invoice_number']}",
                normal_style
            ),
            Paragraph(
                f"<b>Invoice Date:</b> {bill['bill_date']}",
                right_style
            )
        ],
        [
            Paragraph(
                "<b>Customer:</b> "
                + (bill["customer_name"] or "Walk-in Customer"),
                normal_style
            ),
            Paragraph(
                "<b>Phone:</b> " + (bill["phone"] or "N/A"),
                right_style
            )
        ],
        [
            Paragraph(
                "<b>Email:</b> " + (bill["email"] or "N/A"),
                normal_style
            ),
            Paragraph(
                "<b>Address:</b> " + (bill["address"] or "N/A"),
                right_style
            )
        ]
    ]

    details_table = Table(
        invoice_data,
        colWidths=[260, 250]
    )

    details_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1),
             colors.HexColor("#F1F5F9")),
            ("BOX", (0, 0), (-1, -1), 0.7,
             colors.HexColor("#CBD5E1")),
            ("INNERGRID", (0, 0), (-1, -1), 0.4,
             colors.HexColor("#CBD5E1")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
        ])
    )

    story.append(details_table)
    story.append(Spacer(1, 22))

    # Product table
    table_data = [[
        "Product",
        "Qty",
        "Price (Rs.)",
        "GST %",
        "GST (Rs.)",
        "Total (Rs.)"
    ]]

    for item in items:
        table_data.append([
            item["product_name"],
            str(item["quantity"]),
            f"{item['unit_price']:.2f}",
            f"{item['gst_rate']:.2f}",
            f"{item['tax_amount']:.2f}",
            f"{item['total']:.2f}"
        ])

    product_table = Table(
        table_data,
        colWidths=[155, 35, 75, 45, 75, 75],
        repeatRows=1
    )

    product_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#14213D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5,
             colors.HexColor("#CBD5E1")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F1F5F9")]),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
        ])
    )

    story.append(product_table)
    story.append(Spacer(1, 20))

    # Amount summary
    summary_data = [
        ["Subtotal:", f"Rs. {bill['subtotal']:.2f}"],
        ["GST:", f"Rs. {bill['tax_amount']:.2f}"],
        ["Discount:", f"Rs. {bill['discount']:.2f}"],
        ["Grand Total:", f"Rs. {bill['grand_total']:.2f}"]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[350, 160]
    )

    summary_table.setStyle(
        TableStyle([
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("FONTNAME", (0, 0), (-1, -2), "Helvetica"),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("TEXTCOLOR", (0, -1), (-1, -1),
             colors.HexColor("#087E8B")),
            ("LINEABOVE", (0, -1), (-1, -1), 1,
             colors.HexColor("#14213D")),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(summary_table)
    story.append(Spacer(1, 35))

    # Footer
    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER
    )

    story.append(
        Paragraph(
            "Thank you for your purchase!",
            footer_style
        )
    )
    story.append(Spacer(1, 5))
    story.append(
        Paragraph(
            "Generated by Automated Billing System",
            footer_style
        )
    )

    document.build(story)

    return str(pdf_path)
