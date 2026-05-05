from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal


class PaymentCreate(BaseModel):
    ReferenceType: str  # Sale or Purchase
    ReferenceID: int
    Amount: Decimal
    Mode: str = "Cash"
    Notes: Optional[str] = None

class PaymentOut(BaseModel):
    PaymentID: int
    ReferenceType: str
    ReferenceID: int
    Amount: Decimal
    PaymentDate: datetime
    Mode: str
    Notes: Optional[str] = None
    CreatedAt: Optional[datetime] = None
    class Config:
        from_attributes = True
