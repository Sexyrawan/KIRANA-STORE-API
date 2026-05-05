from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from services.report_service import (
    get_dashboard_stats,
    get_top_products,
    get_low_stock_variants,
    get_expiry_alerts,
    get_price_comparison,
    get_stock_summary,
)

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db)):
    return get_dashboard_stats(db)


@router.get("/top-products")
def top_products(limit: int = 10, db: Session = Depends(get_db)):
    return get_top_products(db, limit)


@router.get("/low-stock")
def low_stock(db: Session = Depends(get_db)):
    return get_low_stock_variants(db)


@router.get("/expiry-alerts")
def expiry_alerts(days: int = 90, db: Session = Depends(get_db)):
    return get_expiry_alerts(db, days)


@router.get("/price-comparison")
def price_comparison(db: Session = Depends(get_db)):
    return get_price_comparison(db)


@router.get("/stock-summary")
def stock_summary(db: Session = Depends(get_db)):
    return get_stock_summary(db)
