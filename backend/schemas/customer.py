from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal


class CustomerBase(BaseModel):
    CustomerName: str
    Phone: str
    Address: Optional[str] = None
    CreditLimit: Optional[Decimal] = Decimal("0.00")

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    CustomerName: Optional[str] = None
    Phone: Optional[str] = None
    Address: Optional[str] = None
    CreditLimit: Optional[Decimal] = None

class CustomerOut(CustomerBase):
    CustomerID: int
    CreatedAt: Optional[datetime] = None
    class Config:
        from_attributes = True

class CustomerOutstanding(BaseModel):
    CustomerID: int
    CustomerName: str
    Phone: str
    CreditLimit: Decimal
    OutstandingAmount: Decimal
    class Config:
        from_attributes = True
