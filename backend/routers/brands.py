from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.brand import Brand
from schemas.brand import BrandCreate, BrandUpdate, BrandOut
from typing import List

router = APIRouter(prefix="/api/brands", tags=["Brands"])


def build_brand_tree(brands, parent_id=None):
    tree = []
    for b in brands:
        if b.ParentBrandID == parent_id:
            node = {
                "BrandID": b.BrandID,
                "BrandName": b.BrandName,
                "ParentBrandID": b.ParentBrandID,
                "children": build_brand_tree(brands, b.BrandID),
            }
            tree.append(node)
    return tree


@router.get("/", response_model=List[BrandOut])
def list_brands(db: Session = Depends(get_db)):
    return db.query(Brand).all()


@router.get("/tree")
def brand_tree(db: Session = Depends(get_db)):
    brands = db.query(Brand).all()
    return build_brand_tree(brands, None)


@router.get("/{brand_id}", response_model=BrandOut)
def get_brand(brand_id: int, db: Session = Depends(get_db)):
    b = db.query(Brand).filter(Brand.BrandID == brand_id).first()
    if not b:
        raise HTTPException(404, "Brand not found")
    return b


@router.post("/", response_model=BrandOut)
def create_brand(data: BrandCreate, db: Session = Depends(get_db)):
    b = Brand(**data.model_dump())
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


@router.put("/{brand_id}", response_model=BrandOut)
def update_brand(brand_id: int, data: BrandUpdate, db: Session = Depends(get_db)):
    b = db.query(Brand).filter(Brand.BrandID == brand_id).first()
    if not b:
        raise HTTPException(404, "Brand not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(b, k, v)
    db.commit()
    db.refresh(b)
    return b


@router.delete("/{brand_id}")
def delete_brand(brand_id: int, db: Session = Depends(get_db)):
    b = db.query(Brand).filter(Brand.BrandID == brand_id).first()
    if not b:
        raise HTTPException(404, "Brand not found")
    db.delete(b)
    db.commit()
    return {"message": "Brand deleted"}
