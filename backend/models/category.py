from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class Category(Base):
    __tablename__ = "Category"

    CategoryID = Column(Integer, primary_key=True, autoincrement=True)
    CategoryName = Column(String(100), nullable=False)
    ParentCategoryID = Column(Integer, ForeignKey("Category.CategoryID"), nullable=True)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    parent = relationship("Category", remote_side=[CategoryID], backref="children")
    products = relationship("Product", back_populates="category")
