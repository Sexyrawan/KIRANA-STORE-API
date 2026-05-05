from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.category import Category
from schemas.category import CategoryCreate, CategoryUpdate, CategoryOut, CategoryTree
from typing import List

router = APIRouter(prefix="/api/categories", tags=["Categories"])


def build_tree(categories, parent_id=None):
    tree = []
    for cat in categories:
        if cat.ParentCategoryID == parent_id:
            node = {
                "CategoryID": cat.CategoryID,
                "CategoryName": cat.CategoryName,
                "ParentCategoryID": cat.ParentCategoryID,
                "children": build_tree(categories, cat.CategoryID),
            }
            tree.append(node)
    return tree


@router.get("/", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).all()


@router.get("/tree")
def category_tree(db: Session = Depends(get_db)):
    cats = db.query(Category).all()
    return build_tree(cats, None)


@router.get("/{category_id}", response_model=CategoryOut)
def get_category(category_id: int, db: Session = Depends(get_db)):
    cat = db.query(Category).filter(Category.CategoryID == category_id).first()
    if not cat:
        raise HTTPException(404, "Category not found")
    return cat


@router.post("/", response_model=CategoryOut)
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    cat = Category(**data.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db)):
    cat = db.query(Category).filter(Category.CategoryID == category_id).first()
    if not cat:
        raise HTTPException(404, "Category not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(cat, k, v)
    db.commit()
    db.refresh(cat)
    return cat


@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    cat = db.query(Category).filter(Category.CategoryID == category_id).first()
    if not cat:
        raise HTTPException(404, "Category not found")
    children = db.query(Category).filter(Category.ParentCategoryID == category_id).count()
    if children > 0:
        raise HTTPException(400, "Cannot delete: has child categories")
    db.delete(cat)
    db.commit()
    return {"message": "Category deleted"}
