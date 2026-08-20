from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os


# --------------------------------------------------
# REGISTER UNICODE FONT
# --------------------------------------------------

FONT_PATH = os.path.join(
    os.path.dirname(__file__),
    "DejaVuSans.ttf"
)

FONT_BOLD_PATH = os.path.join(
    os.path.dirname(__file__),
    "DejaVuSans-Bold.ttf"
)

pdfmetrics.registerFont(
    TTFont("DejaVuSans", FONT_PATH)
)

pdfmetrics.registerFont(
    TTFont("DejaVuSans-Bold", FONT_BOLD_PATH)
)


# --------------------------------------------------
# GENERATE INVOICE PDF
# --------------------------------------------------

def generate_invoice_pdf(invoice, customer, file_path):

    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    # --------------------------------------------------
    # STYLES
    # --------------------------------------------------

    title_style = ParagraphStyle(
        "InvoiceTitle",
        parent=styles["Title"],
        fontName="DejaVuSans-Bold",
        fontSize=22,
        leading=26,
        alignment=1,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=12
    )

    normal_style = ParagraphStyle(
        "NormalStyle",
        parent=styles["Normal"],
        fontName="DejaVuSans",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#374151")
    )

    bold_style = ParagraphStyle(
        "BoldStyle",
        parent=normal_style,
        fontName="DejaVuSans-Bold"
    )

    section_style = ParagraphStyle(
        "SectionStyle",
        parent=normal_style,
        fontName="DejaVuSans-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#111827"),
        spaceAfter=5
    )

    story = []

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

    story.append(
        Paragraph(
            "AI INVOICE AUTOMATION",
            title_style
        )
    )

    invoice_info = [
        [
            Paragraph(
                f"<b>Invoice Number:</b> {invoice.invoice_number}",
                normal_style
            ),
            Paragraph(
                f"<b>Invoice Date:</b> {invoice.invoice_date}",
                normal_style
            )
        ],
        [
            Paragraph(
                f"<b>Due Date:</b> {invoice.due_date or 'N/A'}",
                normal_style
            ),
            Paragraph(
                f"<b>Payment Status:</b> {invoice.payment_status}",
                normal_style
            )
        ]
    ]

    info_table = Table(
        invoice_info,
        colWidths=[85 * mm, 85 * mm]
    )

    info_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )

    story.append(info_table)

    story.append(
        Spacer(1, 12)
    )

    # --------------------------------------------------
    # DIVIDER
    # --------------------------------------------------

    divider = Table(
        [[""]],
        colWidths=[170 * mm],
        rowHeights=[1]
    )

    divider.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#D1D5DB")
                )
            ]
        )
    )

    story.append(divider)

    story.append(
        Spacer(1, 15)
    )

    # --------------------------------------------------
    # CUSTOMER
    # --------------------------------------------------

    story.append(
        Paragraph(
            "BILL TO",
            section_style
        )
    )

    customer_details = (
        f"<b>{customer.name}</b><br/>"
        f"{customer.email}<br/>"
        f"{customer.phone or ''}<br/>"
        f"{customer.address or ''}"
    )

    story.append(
        Paragraph(
            customer_details,
            normal_style
        )
    )

    story.append(
        Spacer(1, 18)
    )

    # --------------------------------------------------
    # ITEMS TABLE
    # --------------------------------------------------

    table_data = [
        [
            "Product",
            "Quantity",
            "Unit Price",
            "Tax %",
            "Amount"
        ]
    ]

    for item in invoice.items:

        table_data.append(
            [
                Paragraph(
                    str(item.product_name),
                    normal_style
                ),
                str(item.quantity),
                f"₹{item.unit_price:,.2f}",
                f"{item.tax_rate:.2f}%",
                f"₹{item.amount:,.2f}"
            ]
        )

    items_table = Table(
        table_data,
        colWidths=[
            55 * mm,
            25 * mm,
            30 * mm,
            20 * mm,
            40 * mm
        ],
        repeatRows=1
    )

    items_table.setStyle(
        TableStyle(
            [
                # Header
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#E5E7EB")
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#111827")
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "DejaVuSans-Bold"
                ),

                # Font
                (
                    "FONTNAME",
                    (0, 1),
                    (-1, -1),
                    "DejaVuSans"
                ),

                # Grid
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#9CA3AF")
                ),

                # Alignment
                (
                    "ALIGN",
                    (1, 1),
                    (-1, -1),
                    "RIGHT"
                ),
                (
                    "ALIGN",
                    (0, 0),
                    (0, -1),
                    "LEFT"
                ),

                # Vertical
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),

                # Padding
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                )
            ]
        )
    )

    story.append(items_table)

    story.append(
        Spacer(1, 18)
    )

    # --------------------------------------------------
    # TOTALS
    # --------------------------------------------------

    totals_data = [
        [
            Paragraph(
                "<b>Subtotal</b>",
                normal_style
            ),
            f"₹{invoice.subtotal:,.2f}"
        ],
        [
            Paragraph(
                "<b>Tax</b>",
                normal_style
            ),
            f"₹{invoice.tax:,.2f}"
        ],
        [
            Paragraph(
                "<b>Total</b>",
                normal_style
            ),
            f"₹{invoice.total:,.2f}"
        ]
    ]

    totals_table = Table(
        totals_data,
        colWidths=[
            45 * mm,
            45 * mm
        ],
        hAlign="RIGHT"
    )

    totals_table.setStyle(
        TableStyle(
            [
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.5,
                    colors.HexColor("#9CA3AF")
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, -1),
                    "DejaVuSans"
                ),
                (
                    "FONTNAME",
                    (0, 2),
                    (-1, 2),
                    "DejaVuSans-Bold"
                ),
                (
                    "ALIGN",
                    (1, 0),
                    (1, -1),
                    "RIGHT"
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "MIDDLE"
                ),
                (
                    "BACKGROUND",
                    (0, 2),
                    (-1, 2),
                    colors.HexColor("#E5E7EB")
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    8
                )
            ]
        )
    )

    story.append(
        totals_table
    )

    story.append(
        Spacer(1, 25)
    )

    # --------------------------------------------------
    # FOOTER MESSAGE
    # --------------------------------------------------

    story.append(
        Paragraph(
            "Thank you for your business!",
            ParagraphStyle(
                "FooterStyle",
                parent=normal_style,
                alignment=1,
                fontSize=10,
                textColor=colors.HexColor("#6B7280")
            )
        )
    )

    # --------------------------------------------------
    # BUILD PDF
    # --------------------------------------------------

    document.build(story)