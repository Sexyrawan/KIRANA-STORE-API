from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, func, SmallInteger
from sqlalchemy.orm import relationship
from database import Base


class Product(Base):
    __tablename__ = "Product"

    ProductID = Column(Integer, primary_key=True, autoincrement=True)
    ProductName = Column(String(200), nullable=False)
    BrandID = Column(Integer, ForeignKey("Brand.BrandID"), nullable=False)
    CategoryID = Column(Integer, ForeignKey("Category.CategoryID"), nullable=False)
    DefaultUnit = Column(String(20), default="pcs")
    ReorderLevel = Column(Integer, default=10)
    IsActive = Column(SmallInteger, default=1)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    brand = relationship("Brand", back_populates="products")
    category = relationship("Category", back_populates="products")
    variants = relationship("ProductVariant", back_populates="product")
