from sqlalchemy import Column, Integer, String, DECIMAL, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class ProductVariant(Base):
    __tablename__ = "ProductVariant"

    VariantID = Column(Integer, primary_key=True, autoincrement=True)
    ProductID = Column(Integer, ForeignKey("Product.ProductID"), nullable=False)
    Size = Column(DECIMAL(10, 2), nullable=False)
    Unit = Column(String(20), nullable=False)
    MRP = Column(DECIMAL(10, 2), nullable=False)
    SellingPrice = Column(DECIMAL(10, 2), nullable=False)
    StockQuantity = Column(Integer, default=0)
    ReorderLevel = Column(Integer, default=5)
    SKU = Column(String(50), nullable=False, unique=True)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    product = relationship("Product", back_populates="variants")
    batches = relationship("Batch", back_populates="variant")
    sale_items = relationship("SaleItem", back_populates="variant")
    inventory_transactions = relationship("InventoryTransaction", back_populates="variant")
