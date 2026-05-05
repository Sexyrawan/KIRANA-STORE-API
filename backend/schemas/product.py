from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class ProductBase(BaseModel):
    ProductName: str
    BrandID: int
    CategoryID: int
    DefaultUnit: Optional[str] = "pcs"
    ReorderLevel: Optional[int] = 10
    IsActive: Optional[int] = 1

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    ProductName: Optional[str] = None
    BrandID: Optional[int] = None
    CategoryID: Optional[int] = None
    DefaultUnit: Optional[str] = None
    ReorderLevel: Optional[int] = None
    IsActive: Optional[int] = None

class ProductOut(ProductBase):
    ProductID: int
    CreatedAt: Optional[datetime] = None
    BrandName: Optional[str] = None
    CategoryName: Optional[str] = None
    class Config:
        from_attributes = True
