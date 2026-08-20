from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine, Base

from app.models.customer import Customer
from app.models.invoice import Invoice, InvoiceItem

from app.routes.customers import router as customers_router

from app.routes.invoices import router as invoices_router
from app.routes.ai import router as ai_router

app = FastAPI(title="AI Invoice Automation")


Base.metadata.create_all(bind=engine)


app.include_router(customers_router)
app.include_router(invoices_router)
app.include_router(ai_router)

@app.get("/")
def root():
    return {"message": "AI Invoice Automation API is running"}


@app.get("/test-db")
def test_database():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "result": result.scalar()
        }