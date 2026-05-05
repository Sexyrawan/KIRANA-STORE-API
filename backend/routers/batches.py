from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.batch import Batch
from schemas.batch import BatchCreate, BatchUpdate, BatchOut
from typing import List

router = APIRouter(prefix="/api/batches", tags=["Batches"])


@router.get("/", response_model=List[BatchOut])
def list_batches(variant_id: int = None, db: Session = Depends(get_db)):
    q = db.query(Batch)
    if variant_id:
        q = q.filter(Batch.VariantID == variant_id)
    return q.order_by(Batch.ExpiryDate.asc()).all()


@router.get("/{batch_id}", response_model=BatchOut)
def get_batch(batch_id: int, db: Session = Depends(get_db)):
    b = db.query(Batch).filter(Batch.BatchID == batch_id).first()
    if not b:
        raise HTTPException(404, "Batch not found")
    return b


@router.post("/", response_model=BatchOut)
def create_batch(data: BatchCreate, db: Session = Depends(get_db)):
    b = Batch(**data.model_dump())
    if b.QuantityRemaining is None:
        b.QuantityRemaining = b.QuantityReceived
    db.add(b)
    db.commit()
    db.refresh(b)
    return b


@router.put("/{batch_id}", response_model=BatchOut)
def update_batch(batch_id: int, data: BatchUpdate, db: Session = Depends(get_db)):
    b = db.query(Batch).filter(Batch.BatchID == batch_id).first()
    if not b:
        raise HTTPException(404, "Batch not found")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(b, k, v)
    db.commit()
    db.refresh(b)
    return b


@router.delete("/{batch_id}")
def delete_batch(batch_id: int, db: Session = Depends(get_db)):
    b = db.query(Batch).filter(Batch.BatchID == batch_id).first()
    if not b:
        raise HTTPException(404, "Batch not found")
    db.delete(b)
    db.commit()
    return {"message": "Batch deleted"}
