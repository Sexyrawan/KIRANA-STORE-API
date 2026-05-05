from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class SaleItemCreate(BaseModel):
    VariantID: int
    Quantity: int
    SalePrice: Decimal
    Discount: Optional[Decimal] = Decimal("0.00")

class SaleItemOut(BaseModel):
    SaleItemID: int
    InvoiceID: int
    VariantID: int
    Quantity: int
    SalePrice: Decimal
    Discount: Decimal
    LineTotal: Decimal
    class Config:
        from_attributes = True

class SaleInvoiceCreate(BaseModel):
    CustomerID: Optional[int] = None
    PaymentMode: str = "Cash"
    DiscountAmount: Optional[Decimal] = Decimal("0.00")
    Notes: Optional[str] = None
    items: List[SaleItemCreate]

class SaleInvoiceOut(BaseModel):
    InvoiceID: int
    CustomerID: Optional[int] = None
    InvoiceDate: datetime
    TotalAmount: Decimal
    DiscountAmount: Decimal
    NetAmount: Decimal
    PaymentStatus: str
    PaymentMode: str
    Notes: Optional[str] = None
    CreatedAt: Optional[datetime] = None
    items: List[SaleItemOut] = []
    CustomerName: Optional[str] = None
    class Config:
        from_attributes = True
