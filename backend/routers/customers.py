from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from database import get_db
from models.customer import Customer
from models.sale import SaleInvoice
from models.payment import Payment
from schemas.customer import CustomerCreate, CustomerUpdate, CustomerOut
from typing import List
from decimal import Decimal

router = APIRouter(prefix="/api/customers", tags=["Customers"])


@router.get("/", response_model=List[CustomerOut])
def list_customers(db: Session = Depends(get_db)):
    return db.query(Customer).all()


@router.get("/outstanding")
def customer_outstanding(db: Session = Depends(get_db)):
    results = db.execute(text("SELECT * FROM vw_CustomerOutstanding")).fetchall()
    return [
        {
            "CustomerID": r[0], "CustomerName": r[1], "Phone": r[2],
            "CreditLimit": float(r[3]), "OutstandingAmount": float(r[4])
        }
        for r in results
    ]


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    c = db.query(Customer).filter(Customer.CustomerID == customer_id).first()
    if not c:
        raise HTTPException(404, "Customer not found")
    return c


@router.get("/{customer_id}/ledger")
def customer_ledger(customer_id: int, db: Session = Depends(get_db)):
    invoices = db.query(SaleInvoice).filter(SaleInvoice.CustomerID == customer_id).order_by(SaleInvoice.InvoiceDate.desc()).all()
    payments = db.query(Payment).filter(
        Payment.ReferenceType == "Sale",
        Payment.ReferenceID.in_([inv.InvoiceID for inv in invoices])
    ).all() if invoices else []

    return {
        "invoices": [
            {
                "InvoiceID": inv.InvoiceID, "Date": str(inv.InvoiceDate),
                "NetAmount": float(inv.NetAmount), "PaymentStatus": inv.PaymentStatus,
                "PaymentMode": inv.PaymentMode,
            }
            for inv in invoices
        ],
        "payments": [
            {
                "PaymentID": p.PaymentID, "InvoiceID": p.ReferenceID,
                "Amount": float(p.Amount), "Date": str(p.PaymentDate), "Mode": p.Mode,
            }
            for p in payments
        ],
    }


@router.post("/", response_model=CustomerOut)
def create_customer(data: CustomerCreate, db: Session = Depends(get_db)):
    c = Customer(**data.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/{customer_id}", response_model=CustomerOut)
def update_customer(customer_id: int, data: CustomerUpdate, db: Session = Depends(get_db)):
    c = db.query(Customer).filter(Customer.CustomerID == customer_id).first()
    if not c:
        raise HTTPException(404, "Customer not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(c, k, v)
    db.commit()
    db.refresh(c)
    return c


@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    c = db.query(Customer).filter(Customer.CustomerID == customer_id).first()
    if not c:
        raise HTTPException(404, "Customer not found")
    db.delete(c)
    db.commit()
    return {"message": "Customer deleted"}
