from sqlalchemy import Column, Integer, String, DECIMAL, Date, Enum, Text, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class PurchaseOrder(Base):
    __tablename__ = "PurchaseOrder"

    PurchaseOrderID = Column(Integer, primary_key=True, autoincrement=True)
    SupplierID = Column(Integer, ForeignKey("Supplier.SupplierID"), nullable=False)
    OrderDate = Column(Date, nullable=False)
    ExpectedDelivery = Column(Date, nullable=True)
    Status = Column(Enum("Pending", "Received", "Cancelled"), default="Pending")
    TotalAmount = Column(DECIMAL(12, 2), default=0.00)
    Notes = Column(Text, nullable=True)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    supplier = relationship("Supplier", back_populates="purchase_orders")
    items = relationship("PurchaseItem", back_populates="purchase_order")


class PurchaseItem(Base):
    __tablename__ = "PurchaseItem"

    PurchaseItemID = Column(Integer, primary_key=True, autoincrement=True)
    PurchaseOrderID = Column(Integer, ForeignKey("PurchaseOrder.PurchaseOrderID"), nullable=False)
    VariantID = Column(Integer, ForeignKey("ProductVariant.VariantID"), nullable=False)
    BatchID = Column(Integer, ForeignKey("Batch.BatchID"), nullable=True)
    Quantity = Column(Integer, nullable=False)
    UnitPrice = Column(DECIMAL(10, 2), nullable=False)

    purchase_order = relationship("PurchaseOrder", back_populates="items")
    variant = relationship("ProductVariant")
    batch = relationship("Batch")
