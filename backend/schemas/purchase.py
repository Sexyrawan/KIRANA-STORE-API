from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


class PurchaseItemCreate(BaseModel):
    VariantID: int
    Quantity: int
    UnitPrice: Decimal
    BatchNo: str
    ManufactureDate: Optional[date] = None
    ExpiryDate: Optional[date] = None

class PurchaseItemOut(BaseModel):
    PurchaseItemID: int
    PurchaseOrderID: int
    VariantID: int
    BatchID: Optional[int] = None
    Quantity: int
    UnitPrice: Decimal
    class Config:
        from_attributes = True

class PurchaseOrderBase(BaseModel):
    SupplierID: int
    OrderDate: date
    ExpectedDelivery: Optional[date] = None
    Notes: Optional[str] = None

class PurchaseOrderCreate(PurchaseOrderBase):
    items: List[PurchaseItemCreate]

class PurchaseOrderOut(PurchaseOrderBase):
    PurchaseOrderID: int
    Status: str = "Pending"
    TotalAmount: Decimal = Decimal("0.00")
    CreatedAt: Optional[datetime] = None
    items: List[PurchaseItemOut] = []
    SupplierName: Optional[str] = None
    class Config:
        from_attributes = True
