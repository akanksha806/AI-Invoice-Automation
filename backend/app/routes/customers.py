from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.customer import Customer


router = APIRouter(
    prefix="/customers",
    tags=["Customers"]
)


@router.get("/")
def get_customers(db: Session = Depends(get_db)):
    return db.query(Customer).all()


@router.post("/")
def create_customer(
    name: str,
    email: str,
    phone: str = None,
    address: str = None,
    db: Session = Depends(get_db)
):
    customer = Customer(
        name=name,
        email=email,
        phone=phone,
        address=address
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer