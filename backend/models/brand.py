from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class Brand(Base):
    __tablename__ = "Brand"

    BrandID = Column(Integer, primary_key=True, autoincrement=True)
    BrandName = Column(String(100), nullable=False)
    ParentBrandID = Column(Integer, ForeignKey("Brand.BrandID"), nullable=True)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    parent = relationship("Brand", remote_side=[BrandID], backref="children")
    products = relationship("Product", back_populates="brand")
