"""
Report service — stock valuation, expiry alerts, price comparison, dashboard stats.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from models.variant import ProductVariant
from models.product import Product
from models.batch import Batch
from models.sale import SaleInvoice, SaleItem
from models.purchase import PurchaseOrder, PurchaseItem
from models.customer import Customer
from models.payment import Payment
from datetime import datetime, date, timedelta
from decimal import Decimal


def get_dashboard_stats(db: Session):
    """Get dashboard statistics."""
    today = date.today()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())

    # Today's sales
    today_sales = db.query(func.coalesce(func.sum(SaleInvoice.NetAmount), 0)).filter(
        SaleInvoice.InvoiceDate.between(today_start, today_end)
    ).scalar()

    today_invoices = db.query(func.count(SaleInvoice.InvoiceID)).filter(
        SaleInvoice.InvoiceDate.between(today_start, today_end)
    ).scalar()

    # Low stock count
    low_stock = db.query(func.count(ProductVariant.VariantID)).filter(
        ProductVariant.StockQuantity < ProductVariant.ReorderLevel
    ).scalar()

    # Pending credit
    pending_invoices = db.query(func.coalesce(func.sum(SaleInvoice.NetAmount), 0)).filter(
        SaleInvoice.PaymentStatus.in_(["Pending", "Partial"])
    ).scalar()

    paid_against_pending = db.query(func.coalesce(func.sum(Payment.Amount), 0)).filter(
        Payment.ReferenceType == "Sale",
        Payment.ReferenceID.in_(
            db.query(SaleInvoice.InvoiceID).filter(
                SaleInvoice.PaymentStatus.in_(["Pending", "Partial"])
            )
        )
    ).scalar()

    pending_credit = (pending_invoices or Decimal("0")) - (paid_against_pending or Decimal("0"))

    # Total products
    total_products = db.query(func.count(Product.ProductID)).scalar()

    # Total stock value
    stock_value = db.query(
        func.coalesce(func.sum(ProductVariant.StockQuantity * ProductVariant.SellingPrice), 0)
    ).scalar()

    # Expiring soon (within 30 days)
    expiry_threshold = today + timedelta(days=30)
    expiring_soon = db.query(func.count(Batch.BatchID)).filter(
        Batch.ExpiryDate <= expiry_threshold,
        Batch.ExpiryDate >= today,
        Batch.QuantityRemaining > 0
    ).scalar()

    return {
        "todaySales": float(today_sales or 0),
        "todayInvoices": int(today_invoices or 0),
        "lowStockCount": int(low_stock or 0),
        "pendingCredit": float(pending_credit or 0),
        "totalProducts": int(total_products or 0),
        "stockValue": float(stock_value or 0),
        "expiringSoon": int(expiring_soon or 0),
    }


def get_top_products(db: Session, limit: int = 10):
    """Get top selling products."""
    results = (
        db.query(
            Product.ProductName,
            func.sum(SaleItem.Quantity).label("total_qty"),
            func.sum(SaleItem.LineTotal).label("total_revenue"),
        )
        .join(ProductVariant, SaleItem.VariantID == ProductVariant.VariantID)
        .join(Product, ProductVariant.ProductID == Product.ProductID)
        .group_by(Product.ProductID, Product.ProductName)
        .order_by(desc("total_revenue"))
        .limit(limit)
        .all()
    )
    return [{"name": r[0], "quantity": int(r[1]), "revenue": float(r[2])} for r in results]


def get_low_stock_variants(db: Session):
    """Get variants below reorder level."""
    results = (
        db.query(ProductVariant, Product.ProductName)
        .join(Product, ProductVariant.ProductID == Product.ProductID)
        .filter(ProductVariant.StockQuantity < ProductVariant.ReorderLevel)
        .order_by((ProductVariant.ReorderLevel - ProductVariant.StockQuantity).desc())
        .all()
    )
    return [
        {
            "VariantID": v.VariantID,
            "ProductName": name,
            "SKU": v.SKU,
            "Size": float(v.Size),
            "Unit": v.Unit,
            "StockQuantity": v.StockQuantity,
            "ReorderLevel": v.ReorderLevel,
            "Deficit": v.ReorderLevel - v.StockQuantity,
        }
        for v, name in results
    ]


def get_expiry_alerts(db: Session, days: int = 90):
    """Get batches expiring within given days."""
    threshold = date.today() + timedelta(days=days)
    results = (
        db.query(Batch, Product.ProductName, ProductVariant.SKU)
        .join(ProductVariant, Batch.VariantID == ProductVariant.VariantID)
        .join(Product, ProductVariant.ProductID == Product.ProductID)
        .filter(Batch.ExpiryDate <= threshold, Batch.QuantityRemaining > 0)
        .order_by(Batch.ExpiryDate.asc())
        .all()
    )
    today_ = date.today()
    return [
        {
            "BatchNo": b.BatchNo,
            "ProductName": name,
            "SKU": sku,
            "ExpiryDate": str(b.ExpiryDate),
            "DaysLeft": (b.ExpiryDate - today_).days if b.ExpiryDate else None,
            "QuantityRemaining": b.QuantityRemaining,
            "PurchasePrice": float(b.PurchasePrice),
        }
        for b, name, sku in results
    ]


def get_price_comparison(db: Session):
    """
    'Sasta Saman' — Compare purchase prices across orders.
    Shows which items had price changes and which salesman got better rates.
    """
    results = (
        db.query(
            Product.ProductName,
            ProductVariant.SKU,
            ProductVariant.Size,
            ProductVariant.Unit,
            PurchaseItem.UnitPrice,
            PurchaseOrder.OrderDate,
            PurchaseOrder.SupplierID,
        )
        .join(ProductVariant, PurchaseItem.VariantID == ProductVariant.VariantID)
        .join(Product, ProductVariant.ProductID == Product.ProductID)
        .join(PurchaseOrder, PurchaseItem.PurchaseOrderID == PurchaseOrder.PurchaseOrderID)
        .order_by(Product.ProductName, PurchaseOrder.OrderDate.desc())
        .all()
    )

    comparisons = {}
    for name, sku, size, unit, price, order_date, supplier_id in results:
        key = sku
        if key not in comparisons:
            comparisons[key] = {
                "ProductName": name,
                "SKU": sku,
                "Size": float(size),
                "Unit": unit,
                "purchases": [],
            }
        comparisons[key]["purchases"].append({
            "price": float(price),
            "date": str(order_date),
            "supplierID": supplier_id,
        })

    # Calculate price changes
    result_list = []
    for key, data in comparisons.items():
        purchases = data["purchases"]
        if len(purchases) >= 2:
            latest = purchases[0]["price"]
            previous = purchases[1]["price"]
            change = latest - previous
            data["priceChange"] = change
            data["changePercent"] = round((change / previous) * 100, 2) if previous else 0
        else:
            data["priceChange"] = 0
            data["changePercent"] = 0
        result_list.append(data)

    return result_list


def get_stock_summary(db: Session):
    """Stock valuation summary by product."""
    results = (
        db.query(
            Product.ProductName,
            ProductVariant.SKU,
            ProductVariant.Size,
            ProductVariant.Unit,
            ProductVariant.MRP,
            ProductVariant.SellingPrice,
            ProductVariant.StockQuantity,
        )
        .join(ProductVariant, Product.ProductID == ProductVariant.ProductID)
        .filter(Product.IsActive == 1)
        .order_by(Product.ProductName)
        .all()
    )
    return [
        {
            "ProductName": r[0],
            "SKU": r[1],
            "Size": float(r[2]),
            "Unit": r[3],
            "MRP": float(r[4]),
            "SellingPrice": float(r[5]),
            "StockQuantity": r[6],
            "StockValue": float(r[5]) * r[6],
        }
        for r in results
    ]
