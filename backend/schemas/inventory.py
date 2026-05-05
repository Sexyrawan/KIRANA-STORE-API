from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal


class InventoryTransactionCreate(BaseModel):
    VariantID: int
    BatchID: Optional[int] = None
    Type: str  # Purchase, Sale, Return, Adjustment
    Quantity: int
    ReferenceType: Optional[str] = "Manual"
    ReferenceID: Optional[int] = None
    Notes: Optional[str] = None

class InventoryTransactionOut(BaseModel):
    TransactionID: int
    VariantID: int
    BatchID: Optional[int] = None
    TransactionDate: datetime
    Type: str
    Quantity: int
    ReferenceType: Optional[str] = None
    ReferenceID: Optional[int] = None
    Notes: Optional[str] = None
    class Config:
        from_attributes = True
