from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.inventory import InventoryTransaction
from models.variant import ProductVariant
from schemas.inventory import InventoryTransactionCreate, InventoryTransactionOut
from typing import List

router = APIRouter(prefix="/api/inventory", tags=["Inventory"])


@router.get("/", response_model=List[InventoryTransactionOut])
def list_transactions(variant_id: int = None, db: Session = Depends(get_db)):
    q = db.query(InventoryTransaction)
    if variant_id:
        q = q.filter(InventoryTransaction.VariantID == variant_id)
    return q.order_by(InventoryTransaction.TransactionDate.desc()).limit(500).all()


@router.post("/adjustment")
def create_adjustment(data: InventoryTransactionCreate, db: Session = Depends(get_db)):
    """Manual stock adjustment."""
    txn = InventoryTransaction(
        VariantID=data.VariantID,
        BatchID=data.BatchID,
        Type="Adjustment",
        Quantity=data.Quantity,
        ReferenceType="Manual",
        Notes=data.Notes,
    )
    db.add(txn)

    variant = db.query(ProductVariant).filter(ProductVariant.VariantID == data.VariantID).first()
    if variant:
        variant.StockQuantity += data.Quantity

    db.commit()
    return {"message": "Stock adjustment recorded"}
