from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from schemas.sale import SaleInvoiceCreate, SaleInvoiceOut
from services.sale_service import create_sale_invoice
from models.sale import SaleInvoice, SaleItem
from models.customer import Customer
from typing import List

router = APIRouter(prefix="/api/sales", tags=["Sales"])


@router.get("/")
def list_sales(db: Session = Depends(get_db)):
    invoices = db.query(SaleInvoice).order_by(SaleInvoice.InvoiceDate.desc()).all()
    result = []
    for inv in invoices:
        cust = db.query(Customer).filter(Customer.CustomerID == inv.CustomerID).first() if inv.CustomerID else None
        items = db.query(SaleItem).filter(SaleItem.InvoiceID == inv.InvoiceID).all()
        result.append({
            "InvoiceID": inv.InvoiceID,
            "CustomerID": inv.CustomerID,
            "CustomerName": cust.CustomerName if cust else "Walk-in",
            "InvoiceDate": str(inv.InvoiceDate),
            "TotalAmount": float(inv.TotalAmount),
            "DiscountAmount": float(inv.DiscountAmount),
            "NetAmount": float(inv.NetAmount),
            "PaymentStatus": inv.PaymentStatus,
            "PaymentMode": inv.PaymentMode,
            "items": [
                {
                    "SaleItemID": si.SaleItemID,
                    "VariantID": si.VariantID,
                    "Quantity": si.Quantity,
                    "SalePrice": float(si.SalePrice),
                    "Discount": float(si.Discount),
                    "LineTotal": float(si.LineTotal),
                }
                for si in items
            ],
        })
    return result


@router.get("/{invoice_id}")
def get_sale(invoice_id: int, db: Session = Depends(get_db)):
    inv = db.query(SaleInvoice).filter(SaleInvoice.InvoiceID == invoice_id).first()
    if not inv:
        raise HTTPException(404, "Invoice not found")
    cust = db.query(Customer).filter(Customer.CustomerID == inv.CustomerID).first() if inv.CustomerID else None
    items = db.query(SaleItem).filter(SaleItem.InvoiceID == inv.InvoiceID).all()
    return {
        "InvoiceID": inv.InvoiceID,
        "CustomerID": inv.CustomerID,
        "CustomerName": cust.CustomerName if cust else "Walk-in",
        "InvoiceDate": str(inv.InvoiceDate),
        "TotalAmount": float(inv.TotalAmount),
        "DiscountAmount": float(inv.DiscountAmount),
        "NetAmount": float(inv.NetAmount),
        "PaymentStatus": inv.PaymentStatus,
        "PaymentMode": inv.PaymentMode,
        "items": [
            {
                "SaleItemID": si.SaleItemID,
                "VariantID": si.VariantID,
                "Quantity": si.Quantity,
                "SalePrice": float(si.SalePrice),
                "Discount": float(si.Discount),
                "LineTotal": float(si.LineTotal),
            }
            for si in items
        ],
    }


@router.post("/")
def create_sale(data: SaleInvoiceCreate, db: Session = Depends(get_db)):
    try:
        invoice = create_sale_invoice(db, data)
        return {"message": "Sale invoice created", "InvoiceID": invoice.InvoiceID}
    except ValueError as e:
        raise HTTPException(400, str(e))
