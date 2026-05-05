from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.variant import ProductVariant
from models.product import Product
from schemas.variant import VariantCreate, VariantUpdate, VariantOut
from typing import List

router = APIRouter(prefix="/api/variants", tags=["Variants"])


@router.get("/", response_model=List[VariantOut])
def list_variants(product_id: int = None, db: Session = Depends(get_db)):
    q = db.query(ProductVariant)
    if product_id:
        q = q.filter(ProductVariant.ProductID == product_id)
    variants = q.all()
    result = []
    for v in variants:
        prod = db.query(Product).filter(Product.ProductID == v.ProductID).first()
        result.append(VariantOut(
            VariantID=v.VariantID, ProductID=v.ProductID, Size=v.Size, Unit=v.Unit,
            MRP=v.MRP, SellingPrice=v.SellingPrice, StockQuantity=v.StockQuantity,
            ReorderLevel=v.ReorderLevel, SKU=v.SKU, CreatedAt=v.CreatedAt,
            ProductName=prod.ProductName if prod else None,
        ))
    return result


@router.get("/{variant_id}", response_model=VariantOut)
def get_variant(variant_id: int, db: Session = Depends(get_db)):
    v = db.query(ProductVariant).filter(ProductVariant.VariantID == variant_id).first()
    if not v:
        raise HTTPException(404, "Variant not found")
    return v


@router.post("/", response_model=VariantOut)
def create_variant(data: VariantCreate, db: Session = Depends(get_db)):
    v = ProductVariant(**data.model_dump())
    db.add(v)
    db.commit()
    db.refresh(v)
    return v


@router.put("/{variant_id}", response_model=VariantOut)
def update_variant(variant_id: int, data: VariantUpdate, db: Session = Depends(get_db)):
    v = db.query(ProductVariant).filter(ProductVariant.VariantID == variant_id).first()
    if not v:
        raise HTTPException(404, "Variant not found")
    for k, val in data.model_dump(exclude_unset=True).items():
        setattr(v, k, val)
    db.commit()
    db.refresh(v)
    return v


@router.delete("/{variant_id}")
def delete_variant(variant_id: int, db: Session = Depends(get_db)):
    v = db.query(ProductVariant).filter(ProductVariant.VariantID == variant_id).first()
    if not v:
        raise HTTPException(404, "Variant not found")
    db.delete(v)
    db.commit()
    return {"message": "Variant deleted"}
