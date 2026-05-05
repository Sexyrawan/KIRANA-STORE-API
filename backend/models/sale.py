from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, Enum, Text, ForeignKey, TIMESTAMP, func
from sqlalchemy.orm import relationship
from database import Base


class SaleInvoice(Base):
    __tablename__ = "SaleInvoice"

    InvoiceID = Column(Integer, primary_key=True, autoincrement=True)
    CustomerID = Column(Integer, ForeignKey("Customer.CustomerID"), nullable=True)
    InvoiceDate = Column(DateTime, nullable=False, server_default=func.now())
    TotalAmount = Column(DECIMAL(12, 2), default=0.00)
    DiscountAmount = Column(DECIMAL(10, 2), default=0.00)
    NetAmount = Column(DECIMAL(12, 2), default=0.00)
    PaymentStatus = Column(Enum("Pending", "Partial", "Paid"), default="Pending")
    PaymentMode = Column(Enum("Cash", "UPI", "Card", "Credit"), default="Cash")
    Notes = Column(Text, nullable=True)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())

    customer = relationship("Customer", back_populates="invoices")
    items = relationship("SaleItem", back_populates="invoice")


class SaleItem(Base):
    __tablename__ = "SaleItem"

    SaleItemID = Column(Integer, primary_key=True, autoincrement=True)
    InvoiceID = Column(Integer, ForeignKey("SaleInvoice.InvoiceID"), nullable=False)
    VariantID = Column(Integer, ForeignKey("ProductVariant.VariantID"), nullable=False)
    Quantity = Column(Integer, nullable=False)
    SalePrice = Column(DECIMAL(10, 2), nullable=False)
    Discount = Column(DECIMAL(10, 2), default=0.00)
    LineTotal = Column(DECIMAL(12, 2), nullable=False)

    invoice = relationship("SaleInvoice", back_populates="items")
    variant = relationship("ProductVariant", back_populates="sale_items")
