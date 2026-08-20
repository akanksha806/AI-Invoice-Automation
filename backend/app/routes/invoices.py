from datetime import date
import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.customer import Customer
from app.models.invoice import Invoice, InvoiceItem
from app.services.invoice_pdf import generate_invoice_pdf


router = APIRouter(
    prefix="/invoices",
    tags=["Invoices"]
)


# --------------------------------------------------
# CREATE INVOICE
# --------------------------------------------------

@router.post("/")
def create_invoice(
    customer_id: int,
    product_name: str,
    quantity: int,
    unit_price: float,
    tax_rate: float = 0.0,
    due_date: date = None,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------
    # 1. Check customer exists
    # --------------------------------------------------

    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # --------------------------------------------------
    # 2. Validate quantity
    # --------------------------------------------------

    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than 0"
        )

    # --------------------------------------------------
    # 3. Validate unit price
    # --------------------------------------------------

    if unit_price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Unit price must be greater than 0"
        )

    # --------------------------------------------------
    # 4. Validate tax rate
    # --------------------------------------------------

    if tax_rate < 0 or tax_rate > 100:
        raise HTTPException(
            status_code=400,
            detail="Tax rate must be between 0 and 100"
        )

    # --------------------------------------------------
    # 5. Validate product name
    # --------------------------------------------------

    if not product_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Product name cannot be empty"
        )

    # --------------------------------------------------
    # 6. Generate invoice number
    # --------------------------------------------------

    invoice_count = db.query(Invoice).count() + 1

    invoice_number = f"INV-{invoice_count:05d}"

    # --------------------------------------------------
    # 7. Calculate subtotal
    # --------------------------------------------------

    subtotal = quantity * unit_price

    # --------------------------------------------------
    # 8. Calculate tax
    # --------------------------------------------------

    tax = subtotal * (tax_rate / 100)

    # --------------------------------------------------
    # 9. Calculate total
    # --------------------------------------------------

    total = subtotal + tax

    # --------------------------------------------------
    # 10. Create invoice
    # --------------------------------------------------

    invoice = Invoice(
        invoice_number=invoice_number,
        customer_id=customer_id,
        invoice_date=date.today(),
        due_date=due_date,
        subtotal=subtotal,
        tax=tax,
        total=total,
        payment_status="Pending"
    )

    db.add(invoice)

    # Get generated invoice ID
    db.flush()

    # --------------------------------------------------
    # 11. Create invoice item
    # --------------------------------------------------

    item = InvoiceItem(
        invoice_id=invoice.id,
        product_name=product_name,
        quantity=quantity,
        unit_price=unit_price,
        tax_rate=tax_rate,
        amount=subtotal
    )

    db.add(item)

    # --------------------------------------------------
    # 12. Save to database
    # --------------------------------------------------

    db.commit()

    db.refresh(invoice)

    # --------------------------------------------------
    # 13. Return invoice details
    # --------------------------------------------------

    return {
        "message": "Invoice created successfully",
        "invoice_id": invoice.id,
        "invoice_number": invoice.invoice_number,
        "customer_id": invoice.customer_id,
        "product_name": product_name,
        "quantity": quantity,
        "unit_price": unit_price,
        "subtotal": subtotal,
        "tax_rate": tax_rate,
        "tax": tax,
        "total": total,
        "payment_status": invoice.payment_status
    }


# --------------------------------------------------
# GET ALL INVOICES
# --------------------------------------------------

@router.get("/")
def get_invoices(
    db: Session = Depends(get_db)
):

    return db.query(Invoice).all()


# --------------------------------------------------
# GENERATE INVOICE PDF
# --------------------------------------------------

@router.get("/{invoice_id}/pdf")
def generate_invoice_pdf_endpoint(
    invoice_id: int,
    db: Session = Depends(get_db)
):

    # --------------------------------------------------
    # 1. Find invoice
    # --------------------------------------------------

    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    # --------------------------------------------------
    # 2. Find customer
    # --------------------------------------------------

    customer = db.query(Customer).filter(
        Customer.id == invoice.customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # --------------------------------------------------
    # 3. Find invoice items
    # --------------------------------------------------

    items = db.query(InvoiceItem).filter(
        InvoiceItem.invoice_id == invoice.id
    ).all()

    # Attach items to invoice object
    invoice.items = items

    # --------------------------------------------------
    # 4. Create folder for generated PDFs
    # --------------------------------------------------

    os.makedirs(
        "generated_invoices",
        exist_ok=True
    )

    # --------------------------------------------------
    # 5. PDF file path
    # --------------------------------------------------

    file_path = os.path.join(
        "generated_invoices",
        f"{invoice.invoice_number}.pdf"
    )

    # --------------------------------------------------
    # 6. Generate PDF
    # --------------------------------------------------

    generate_invoice_pdf(
        invoice=invoice,
        customer=customer,
        file_path=file_path
    )

    # --------------------------------------------------
    # 7. Return PDF file
    # --------------------------------------------------

    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=f"{invoice.invoice_number}.pdf"
    )