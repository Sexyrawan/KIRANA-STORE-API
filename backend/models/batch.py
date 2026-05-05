from sqlalchemy import Column, Integer, String, DECIMAL, Date, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class Batch(Base):
    __tablename__ = "Batch"

    BatchID = Column(Integer, primary_key=True, autoincrement=True)
    BatchNo = Column(String(50), nullable=False, unique=True)
    VariantID = Column(Integer, ForeignKey("ProductVariant.VariantID"), nullable=False)
    SupplierID = Column(Integer, ForeignKey("Supplier.SupplierID"), nullable=False)
    ManufactureDate = Column(Date, nullable=True)
    ExpiryDate = Column(Date, nullable=True)
    PurchasePrice = Column(DECIMAL(10, 2), nullable=False)
    QuantityReceived = Column(Integer, default=0)
    QuantityRemaining = Column(Integer, default=0)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    variant = relationship("ProductVariant", back_populates="batches")
    supplier = relationship("Supplier", back_populates="batches")
    inventory_transactions = relationship("InventoryTransaction", back_populates="batch")
