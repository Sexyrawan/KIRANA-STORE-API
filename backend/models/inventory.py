from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class InventoryTransaction(Base):
    __tablename__ = "InventoryTransaction"

    TransactionID = Column(Integer, primary_key=True, autoincrement=True)
    VariantID = Column(Integer, ForeignKey("ProductVariant.VariantID"), nullable=False)
    BatchID = Column(Integer, ForeignKey("Batch.BatchID"), nullable=True)
    TransactionDate = Column(DateTime, nullable=False, server_default=func.now())
    Type = Column(Enum("Purchase", "Sale", "Return", "Adjustment"), nullable=False)
    Quantity = Column(Integer, nullable=False)
    ReferenceType = Column(Enum("PurchaseOrder", "SaleInvoice", "Manual"), default="Manual")
    ReferenceID = Column(Integer, nullable=True)
    Notes = Column(Text, nullable=True)

    variant = relationship("ProductVariant", back_populates="inventory_transactions")
    batch = relationship("Batch", back_populates="inventory_transactions")
