from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.purchase import PurchaseOrder, PurchaseItem
from models.batch import Batch
from models.variant import ProductVariant
from models.supplier import Supplier
from schemas.purchase import PurchaseOrderCreate, PurchaseOrderOut
from services.stock_service import add_stock
from typing import List
from datetime import datetime
from decimal import Decimal

router = APIRouter(prefix="/api/purchases", tags=["Purchases"])


@router.get("/")
def list_purchases(db: Session = Depends(get_db)):
    orders = db.query(PurchaseOrder).order_by(PurchaseOrder.OrderDate.desc()).all()
    result = []
    for po in orders:
        supplier = db.query(Supplier).filter(Supplier.SupplierID == po.SupplierID).first()
        items = db.query(PurchaseItem).filter(PurchaseItem.PurchaseOrderID == po.PurchaseOrderID).all()
        result.append({
            "PurchaseOrderID": po.PurchaseOrderID,
            "SupplierID": po.SupplierID,
            "SupplierName": supplier.SupplierName if supplier else None,
            "OrderDate": str(po.OrderDate),
            "ExpectedDelivery": str(po.ExpectedDelivery) if po.ExpectedDelivery else None,
            "Status": po.Status,
            "TotalAmount": float(po.TotalAmount),
            "Notes": po.Notes,
            "items": [
                {
                    "PurchaseItemID": pi.PurchaseItemID,
                    "VariantID": pi.VariantID,
                    "BatchID": pi.BatchID,
                    "Quantity": pi.Quantity,
                    "UnitPrice": float(pi.UnitPrice),
                }
                for pi in items
            ],
        })
    return result


@router.get("/{po_id}")
def get_purchase(po_id: int, db: Session = Depends(get_db)):
    po = db.query(PurchaseOrder).filter(PurchaseOrder.PurchaseOrderID == po_id).first()
    if not po:
        raise HTTPException(404, "Purchase order not found")
    supplier = db.query(Supplier).filter(Supplier.SupplierID == po.SupplierID).first()
    items = db.query(PurchaseItem).filter(PurchaseItem.PurchaseOrderID == po.PurchaseOrderID).all()
    return {
        "PurchaseOrderID": po.PurchaseOrderID,
        "SupplierID": po.SupplierID,
        "SupplierName": supplier.SupplierName if supplier else None,
        "OrderDate": str(po.OrderDate),
        "ExpectedDelivery": str(po.ExpectedDelivery) if po.ExpectedDelivery else None,
        "Status": po.Status,
        "TotalAmount": float(po.TotalAmount),
        "Notes": po.Notes,
        "items": [
            {
                "PurchaseItemID": pi.PurchaseItemID,
                "VariantID": pi.VariantID,
                "BatchID": pi.BatchID,
                "Quantity": pi.Quantity,
                "UnitPrice": float(pi.UnitPrice),
            }
            for pi in items
        ],
    }


@router.post("/")
def create_purchase(data: PurchaseOrderCreate, db: Session = Depends(get_db)):
    total = Decimal("0.00")
    for item in data.items:
        total += item.UnitPrice * item.Quantity

    po = PurchaseOrder(
        SupplierID=data.SupplierID,
        OrderDate=data.OrderDate,
        ExpectedDelivery=data.ExpectedDelivery,
        Status="Received",
        TotalAmount=total,
        Notes=data.Notes,
    )
    db.add(po)
    db.flush()

    for item in data.items:
        # Create batch
        batch = Batch(
            BatchNo=item.BatchNo,
            VariantID=item.VariantID,
            SupplierID=data.SupplierID,
            ManufactureDate=item.ManufactureDate,
            ExpiryDate=item.ExpiryDate,
            PurchasePrice=item.UnitPrice,
            QuantityReceived=item.Quantity,
            QuantityRemaining=item.Quantity,
        )
        db.add(batch)
        db.flush()

        # Create purchase item
        pi = PurchaseItem(
            PurchaseOrderID=po.PurchaseOrderID,
            VariantID=item.VariantID,
            BatchID=batch.BatchID,
            Quantity=item.Quantity,
            UnitPrice=item.UnitPrice,
        )
        db.add(pi)

        # Update variant stock
        variant = db.query(ProductVariant).filter(ProductVariant.VariantID == item.VariantID).first()
        if variant:
            variant.StockQuantity += item.Quantity

        # Log inventory transaction
        from models.inventory import InventoryTransaction
        txn = InventoryTransaction(
            VariantID=item.VariantID,
            BatchID=batch.BatchID,
            TransactionDate=datetime.now(),
            Type="Purchase",
            Quantity=item.Quantity,
            ReferenceType="PurchaseOrder",
            ReferenceID=po.PurchaseOrderID,
        )
        db.add(txn)

    db.commit()
    return {"message": "Purchase order created", "PurchaseOrderID": po.PurchaseOrderID}


@router.put("/{po_id}/cancel")
def cancel_purchase(po_id: int, db: Session = Depends(get_db)):
    po = db.query(PurchaseOrder).filter(PurchaseOrder.PurchaseOrderID == po_id).first()
    if not po:
        raise HTTPException(404, "Purchase order not found")
    po.Status = "Cancelled"
    db.commit()
    return {"message": "Purchase order cancelled"}
