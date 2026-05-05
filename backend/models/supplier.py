from sqlalchemy import Column, Integer, String, Text, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class Supplier(Base):
    __tablename__ = "Supplier"

    SupplierID = Column(Integer, primary_key=True, autoincrement=True)
    SupplierName = Column(String(150), nullable=False)
    GSTIN = Column(String(15), nullable=True)
    Phone = Column(String(15), nullable=False)
    Email = Column(String(100), nullable=True)
    Address = Column(Text, nullable=True)
    PaymentTerms = Column(String(100), default="Net 30")
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    batches = relationship("Batch", back_populates="supplier")
    purchase_orders = relationship("PurchaseOrder", back_populates="supplier")
