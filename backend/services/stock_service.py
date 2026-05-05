"""
Stock service with FIFO batch consumption logic.
When a sale occurs, consume from the oldest batch first.
"""
from sqlalchemy.orm import Session
from models.batch import Batch
from models.variant import ProductVariant
from models.inventory import InventoryTransaction
from datetime import datetime


def consume_stock_fifo(db: Session, variant_id: int, quantity: int, reference_type: str = "SaleInvoice", reference_id: int = None):
    """
    Consume stock from oldest batches first (FIFO).
    Returns list of (batch_id, qty_consumed) tuples.
    """
    batches = (
        db.query(Batch)
        .filter(Batch.VariantID == variant_id, Batch.QuantityRemaining > 0)
        .order_by(Batch.ManufactureDate.asc(), Batch.BatchID.asc())
        .all()
    )

    remaining = quantity
    consumed = []

    for batch in batches:
        if remaining <= 0:
            break
        take = min(remaining, batch.QuantityRemaining)
        batch.QuantityRemaining -= take
        remaining -= take
        consumed.append((batch.BatchID, take))

        # Log inventory transaction
        txn = InventoryTransaction(
            VariantID=variant_id,
            BatchID=batch.BatchID,
            TransactionDate=datetime.now(),
            Type="Sale",
            Quantity=-take,
            ReferenceType=reference_type,
            ReferenceID=reference_id,
        )
        db.add(txn)

    if remaining > 0:
        raise ValueError(f"Insufficient stock. Short by {remaining} units for variant {variant_id}")

    # Update variant stock
    variant = db.query(ProductVariant).filter(ProductVariant.VariantID == variant_id).first()
    if variant:
        variant.StockQuantity -= quantity

    return consumed


def add_stock(db: Session, variant_id: int, batch_id: int, quantity: int, reference_type: str = "PurchaseOrder", reference_id: int = None):
    """Add stock to a variant and update batch remaining."""
    variant = db.query(ProductVariant).filter(ProductVariant.VariantID == variant_id).first()
    if variant:
        variant.StockQuantity += quantity

    batch = db.query(Batch).filter(Batch.BatchID == batch_id).first()
    if batch:
        batch.QuantityRemaining += quantity
        batch.QuantityReceived += quantity

    txn = InventoryTransaction(
        VariantID=variant_id,
        BatchID=batch_id,
        TransactionDate=datetime.now(),
        Type="Purchase",
        Quantity=quantity,
        ReferenceType=reference_type,
        ReferenceID=reference_id,
    )
    db.add(txn)
    return txn


def return_stock(db: Session, variant_id: int, quantity: int, batch_id: int = None, reference_type: str = "SaleInvoice", reference_id: int = None):
    """Process a return — add stock back."""
    variant = db.query(ProductVariant).filter(ProductVariant.VariantID == variant_id).first()
    if variant:
        variant.StockQuantity += quantity

    if batch_id:
        batch = db.query(Batch).filter(Batch.BatchID == batch_id).first()
        if batch:
            batch.QuantityRemaining += quantity

    txn = InventoryTransaction(
        VariantID=variant_id,
        BatchID=batch_id,
        TransactionDate=datetime.now(),
        Type="Return",
        Quantity=quantity,
        ReferenceType=reference_type,
        ReferenceID=reference_id,
    )
    db.add(txn)
    return txn
