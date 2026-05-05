from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from models.product import Product
from models.brand import Brand
from models.category import Category
from schemas.product import ProductCreate, ProductUpdate, ProductOut
from typing import List, Optional

router = APIRouter(prefix="/api/products", tags=["Products"])


@router.get("/", response_model=List[ProductOut])
def list_products(
    search: Optional[str] = None,
    category_id: Optional[int] = None,
    brand_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(Product)
    if search:
        q = q.filter(Product.ProductName.ilike(f"%{search}%"))
    if category_id:
        q = q.filter(Product.CategoryID == category_id)
    if brand_id:
        q = q.filter(Product.BrandID == brand_id)
    products = q.offset((page - 1) * limit).limit(limit).all()

    result = []
    for p in products:
        brand = db.query(Brand).filter(Brand.BrandID == p.BrandID).first()
        cat = db.query(Category).filter(Category.CategoryID == p.CategoryID).first()
        out = ProductOut(
            ProductID=p.ProductID, ProductName=p.ProductName, BrandID=p.BrandID,
            CategoryID=p.CategoryID, DefaultUnit=p.DefaultUnit, ReorderLevel=p.ReorderLevel,
            IsActive=p.IsActive, CreatedAt=p.CreatedAt,
            BrandName=brand.BrandName if brand else None,
            CategoryName=cat.CategoryName if cat else None,
        )
        result.append(out)
    return result


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.ProductID == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    brand = db.query(Brand).filter(Brand.BrandID == p.BrandID).first()
    cat = db.query(Category).filter(Category.CategoryID == p.CategoryID).first()
    return ProductOut(
        ProductID=p.ProductID, ProductName=p.ProductName, BrandID=p.BrandID,
        CategoryID=p.CategoryID, DefaultUnit=p.DefaultUnit, ReorderLevel=p.ReorderLevel,
        IsActive=p.IsActive, CreatedAt=p.CreatedAt,
        BrandName=brand.BrandName if brand else None,
        CategoryName=cat.CategoryName if cat else None,
    )


@router.post("/", response_model=ProductOut)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    p = Product(**data.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return p


@router.put("/{product_id}", response_model=ProductOut)
def update_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.ProductID == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    return p


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.ProductID == product_id).first()
    if not p:
        raise HTTPException(404, "Product not found")
    db.delete(p)
    db.commit()
    return {"message": "Product deleted"}
