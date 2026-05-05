from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal


class VariantBase(BaseModel):
    ProductID: int
    Size: Decimal
    Unit: str
    MRP: Decimal
    SellingPrice: Decimal
    ReorderLevel: Optional[int] = 5
    SKU: str

class VariantCreate(VariantBase):
    pass

class VariantUpdate(BaseModel):
    Size: Optional[Decimal] = None
    Unit: Optional[str] = None
    MRP: Optional[Decimal] = None
    SellingPrice: Optional[Decimal] = None
    ReorderLevel: Optional[int] = None
    SKU: Optional[str] = None

class VariantOut(VariantBase):
    VariantID: int
    StockQuantity: int = 0
    CreatedAt: Optional[datetime] = None
    ProductName: Optional[str] = None
    class Config:
        from_attributes = True
