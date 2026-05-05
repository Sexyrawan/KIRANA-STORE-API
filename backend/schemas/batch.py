from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from decimal import Decimal


class BatchBase(BaseModel):
    BatchNo: str
    VariantID: int
    SupplierID: int
    ManufactureDate: Optional[date] = None
    ExpiryDate: Optional[date] = None
    PurchasePrice: Decimal
    QuantityReceived: int
    QuantityRemaining: Optional[int] = None

class BatchCreate(BatchBase):
    pass

class BatchUpdate(BaseModel):
    ManufactureDate: Optional[date] = None
    ExpiryDate: Optional[date] = None
    PurchasePrice: Optional[Decimal] = None
    QuantityRemaining: Optional[int] = None

class BatchOut(BatchBase):
    BatchID: int
    CreatedAt: Optional[datetime] = None
    class Config:
        from_attributes = True
