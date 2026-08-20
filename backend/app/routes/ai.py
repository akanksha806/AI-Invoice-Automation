import os
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from google import genai
from google.genai import types

from app.database import get_db
from app.models.customer import Customer
from app.models.invoice import Invoice, InvoiceItem
from app.services.invoice_pdf import generate_invoice_pdf


# --------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

load_dotenv()


# --------------------------------------------------
# GEMINI CLIENT
# --------------------------------------------------

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY is not configured in .env file"
    )

client = genai.Client(
    api_key=api_key
)


# --------------------------------------------------
# ROUTER
# --------------------------------------------------

router = APIRouter(
    prefix="/ai",
    tags=["AI Invoice"]
)


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class InvoiceTextRequest(BaseModel):
    text: str = Field(
        min_length=1,
        description="Unstructured invoice/business text"
    )


# --------------------------------------------------
# AI OUTPUT MODEL
# --------------------------------------------------

class InvoiceExtraction(BaseModel):
    customer_name: Optional[str] = None
    product_name: Optional[str] = None
    quantity: Optional[int] = None
    unit_price: Optional[float] = None
    tax_rate: Optional[float] = None
    due_date: Optional[str] = None


# --------------------------------------------------
# EXTRACT INVOICE INFORMATION USING GEMINI
# --------------------------------------------------

def extract_invoice_data(text: str) -> InvoiceExtraction:

    prompt = f"""
You are an AI invoice data extraction assistant.

Your job is to extract invoice-related information
from the business text provided by the user.

Extract ONLY the following information:

- customer_name
- product_name
- quantity
- unit_price
- tax_rate
- due_date

Rules:

1. Do not invent information.
2. If information is missing, return null.
3. Convert quantity to an integer.
4. Convert unit price to a number.
5. Convert tax rate to a percentage number.
   For example:
   18% -> 18
   5% -> 5
   12% -> 12
6. Keep due_date in YYYY-MM-DD format if possible.
7. Do not calculate subtotal, tax, or total.
8. Do not add any extra fields.

Business text:

{text}
"""

    try:

        response = client.models.generate_content(
            model="gemini-3.6-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=InvoiceExtraction,
                temperature=0
            )
        )

        return InvoiceExtraction.model_validate_json(
            response.text
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"AI extraction failed: {str(e)}"
        )


# --------------------------------------------------
# ENDPOINT 1: EXTRACT INVOICE
# --------------------------------------------------

@router.post("/extract-invoice")
def extract_invoice(
    data: InvoiceTextRequest
):

    extracted_data = extract_invoice_data(
        data.text
    )

    return {
        "message": "Invoice information extracted successfully",
        "data": extracted_data
    }


# --------------------------------------------------
# ENDPOINT 2: CREATE INVOICE USING AI
# --------------------------------------------------

@router.post("/create-invoice")
def create_invoice_using_ai(
    data: InvoiceTextRequest,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------
    # 1. Extract information using Gemini
    # --------------------------------------------------

    extracted = extract_invoice_data(
        data.text
    )


    # --------------------------------------------------
    # 2. Validate required information
    # --------------------------------------------------

    missing_fields = []

    if not extracted.customer_name:
        missing_fields.append("customer_name")

    if not extracted.product_name:
        missing_fields.append("product_name")

    if extracted.quantity is None:
        missing_fields.append("quantity")

    if extracted.unit_price is None:
        missing_fields.append("unit_price")

    if extracted.tax_rate is None:
        missing_fields.append("tax_rate")

    if missing_fields:

        raise HTTPException(
            status_code=400,
            detail={
                "message": "Could not extract all required invoice information",
                "missing_fields": missing_fields,
                "extracted_data": extracted.model_dump()
            }
        )


    # --------------------------------------------------
    # 3. Validate quantity
    # --------------------------------------------------

    if extracted.quantity <= 0:

        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than 0"
        )


    # --------------------------------------------------
    # 4. Validate unit price
    # --------------------------------------------------

    if extracted.unit_price <= 0:

        raise HTTPException(
            status_code=400,
            detail="Unit price must be greater than 0"
        )


    # --------------------------------------------------
    # 5. Validate tax rate
    # --------------------------------------------------

    if extracted.tax_rate < 0 or extracted.tax_rate > 100:

        raise HTTPException(
            status_code=400,
            detail="Tax rate must be between 0 and 100"
        )


    # --------------------------------------------------
    # 6. Find customer
    # --------------------------------------------------

    customer = db.query(Customer).filter(
        Customer.name.ilike(
            extracted.customer_name.strip()
        )
    ).first()


    if not customer:

        raise HTTPException(
            status_code=404,
            detail={
                "message": "Customer not found",
                "customer_name": extracted.customer_name
            }
        )


    # --------------------------------------------------
    # 7. Convert due date
    # --------------------------------------------------

    due_date = None

    if extracted.due_date:

        try:

            due_date = date.fromisoformat(
                extracted.due_date
            )

        except ValueError:

            raise HTTPException(
                status_code=400,
                detail="Invalid due_date format. Expected YYYY-MM-DD"
            )


    # --------------------------------------------------
    # 8. Generate invoice number
    # --------------------------------------------------

    invoice_count = db.query(Invoice).count() + 1

    invoice_number = f"INV-{invoice_count:05d}"


    # --------------------------------------------------
    # 9. Calculate subtotal
    # --------------------------------------------------

    subtotal = (
        extracted.quantity *
        extracted.unit_price
    )


    # --------------------------------------------------
    # 10. Calculate tax
    # --------------------------------------------------

    tax = (
        subtotal *
        (extracted.tax_rate / 100)
    )


    # --------------------------------------------------
    # 11. Calculate total
    # --------------------------------------------------

    total = subtotal + tax


    # --------------------------------------------------
    # 12. Create invoice
    # --------------------------------------------------

    invoice = Invoice(
        invoice_number=invoice_number,
        customer_id=customer.id,
        invoice_date=date.today(),
        due_date=due_date,
        subtotal=subtotal,
        tax=tax,
        total=total,
        payment_status="Pending"
    )

    db.add(invoice)

    db.flush()


    # --------------------------------------------------
    # 13. Create invoice item
    # --------------------------------------------------

    item = InvoiceItem(
        invoice_id=invoice.id,
        product_name=extracted.product_name,
        quantity=extracted.quantity,
        unit_price=extracted.unit_price,
        tax_rate=extracted.tax_rate,
        amount=subtotal
    )

    db.add(item)


    # --------------------------------------------------
    # 14. Save database
    # --------------------------------------------------

    db.commit()

    db.refresh(invoice)


    # --------------------------------------------------
    # 15. Generate PDF
    # --------------------------------------------------

    try:

        items = db.query(InvoiceItem).filter(
            InvoiceItem.invoice_id == invoice.id
        ).all()

        invoice.items = items

        os.makedirs(
            "generated_invoices",
            exist_ok=True
        )

        file_path = os.path.join(
            "generated_invoices",
            f"{invoice.invoice_number}.pdf"
        )

        generate_invoice_pdf(
            invoice=invoice,
            customer=customer,
            file_path=file_path
        )

    except Exception as e:

        # Invoice is already saved.
        # PDF generation failure should not
        # delete the database invoice.

        file_path = None


    # --------------------------------------------------
    # 16. Return result
    # --------------------------------------------------

    return {
        "message": "Invoice created successfully using AI",

        "invoice_id": invoice.id,

        "invoice_number": invoice.invoice_number,

        "customer": {
            "id": customer.id,
            "name": customer.name
        },

        "product_name": extracted.product_name,

        "quantity": extracted.quantity,

        "unit_price": extracted.unit_price,

        "subtotal": subtotal,

        "tax_rate": extracted.tax_rate,

        "tax": tax,

        "total": total,

        "due_date": (
            due_date.isoformat()
            if due_date
            else None
        ),

        "payment_status": invoice.payment_status,

        "pdf_generated": (
            file_path is not None
        )
    }