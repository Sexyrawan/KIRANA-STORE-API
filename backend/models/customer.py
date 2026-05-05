from sqlalchemy import Column, Integer, String, DECIMAL, Text, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class Customer(Base):
    __tablename__ = "Customer"

    CustomerID = Column(Integer, primary_key=True, autoincrement=True)
    CustomerName = Column(String(150), nullable=False)
    Phone = Column(String(15), nullable=False, unique=True)
    Address = Column(Text, nullable=True)
    CreditLimit = Column(DECIMAL(10, 2), default=0.00)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    invoices = relationship("SaleInvoice", back_populates="customer")
