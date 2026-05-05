from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, Enum, Text, TIMESTAMP, func
from database import Base


class Payment(Base):
    __tablename__ = "Payment"

    PaymentID = Column(Integer, primary_key=True, autoincrement=True)
    ReferenceType = Column(Enum("Sale", "Purchase"), nullable=False)
    ReferenceID = Column(Integer, nullable=False)
    Amount = Column(DECIMAL(12, 2), nullable=False)
    PaymentDate = Column(DateTime, nullable=False, server_default=func.now())
    Mode = Column(Enum("Cash", "UPI", "Card", "Cheque"), nullable=False, default="Cash")
    Notes = Column(Text, nullable=True)
    CreatedAt = Column(TIMESTAMP, server_default=func.now())
