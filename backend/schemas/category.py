from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CategoryBase(BaseModel):
    CategoryName: str
    ParentCategoryID: Optional[int] = None

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(CategoryBase):
    CategoryName: Optional[str] = None

class CategoryOut(CategoryBase):
    CategoryID: int
    CreatedAt: Optional[datetime] = None
    class Config:
        from_attributes = True

class CategoryTree(CategoryOut):
    children: List["CategoryTree"] = []
    class Config:
        from_attributes = True
