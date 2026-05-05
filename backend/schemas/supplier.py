from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SupplierBase(BaseModel):
    SupplierName: str
    GSTIN: Optional[str] = None
    Phone: str
    Email: Optional[str] = None
    Address: Optional[str] = None
    PaymentTerms: Optional[str] = "Net 30"

class SupplierCreate(SupplierBase):
    pass

class SupplierUpdate(BaseModel):
    SupplierName: Optional[str] = None
    GSTIN: Optional[str] = None
    Phone: Optional[str] = None
    Email: Optional[str] = None
    Address: Optional[str] = None
    PaymentTerms: Optional[str] = None

class SupplierOut(SupplierBase):
    SupplierID: int
    CreatedAt: Optional[datetime] = None
    class Config:
        from_attributes = True
