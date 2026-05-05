from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class BrandBase(BaseModel):
    BrandName: str
    ParentBrandID: Optional[int] = None

class BrandCreate(BrandBase):
    pass

class BrandUpdate(BrandBase):
    BrandName: Optional[str] = None

class BrandOut(BrandBase):
    BrandID: int
    CreatedAt: Optional[datetime] = None
    class Config:
        from_attributes = True

class BrandTree(BrandOut):
    children: List["BrandTree"] = []
    class Config:
        from_attributes = True
