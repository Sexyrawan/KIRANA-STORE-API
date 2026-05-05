from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.payment import Payment
from models.sale import SaleInvoice
from schemas.payment import PaymentCreate, PaymentOut
from typing import List
from decimal import Decimal
from sqlalchemy import func

router = APIRouter(prefix="/api/payments", tags=["Payments"])


@router.get("/", response_model=List[PaymentOut])
def list_payments(reference_type: str = None, reference_id: int = None, db: Session = Depends(get_db)):
    q = db.query(Payment)
    if reference_type:
        q = q.filter(Payment.ReferenceType == reference_type)
    if reference_id:
        q = q.filter(Payment.ReferenceID == reference_id)
    return q.order_by(Payment.PaymentDate.desc()).all()


@router.post("/")
def record_payment(data: PaymentCreate, db: Session = Depends(get_db)):
    payment = Payment(
        ReferenceType=data.ReferenceType,
        ReferenceID=data.ReferenceID,
        Amount=data.Amount,
        Mode=data.Mode,
        Notes=data.Notes,
    )
    db.add(payment)

    # Update invoice payment status if Sale payment
    if data.ReferenceType == "Sale":
        invoice = db.query(SaleInvoice).filter(SaleInvoice.InvoiceID == data.ReferenceID).first()
        if invoice:
            total_paid = db.query(func.coalesce(func.sum(Payment.Amount), 0)).filter(
                Payment.ReferenceType == "Sale",
                Payment.ReferenceID == data.ReferenceID,
            ).scalar() or Decimal("0")
            total_paid += data.Amount

            if total_paid >= invoice.NetAmount:
                invoice.PaymentStatus = "Paid"
            elif total_paid > 0:
                invoice.PaymentStatus = "Partial"

    db.commit()
    return {"message": "Payment recorded", "PaymentID": payment.PaymentID}
