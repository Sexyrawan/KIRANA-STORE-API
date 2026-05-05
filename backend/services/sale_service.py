"""
Sale service — handles invoice creation with auto stock deduction and credit management.
"""
from sqlalchemy.orm import Session
from models.sale import SaleInvoice, SaleItem
from models.customer import Customer
from models.payment import Payment
from services.stock_service import consume_stock_fifo
from schemas.sale import SaleInvoiceCreate
from datetime import datetime
from decimal import Decimal


def create_sale_invoice(db: Session, data: SaleInvoiceCreate):
    """Create a sale invoice with automatic FIFO stock deduction."""
    total = Decimal("0.00")
    sale_items = []

    for item in data.items:
        line_total = (item.SalePrice * item.Quantity) - (item.Discount or Decimal("0.00"))
        total += line_total
        sale_items.append({
            "VariantID": item.VariantID,
            "Quantity": item.Quantity,
            "SalePrice": item.SalePrice,
            "Discount": item.Discount or Decimal("0.00"),
            "LineTotal": line_total,
        })

    net_amount = total - (data.DiscountAmount or Decimal("0.00"))

    # Determine payment status
    if data.PaymentMode == "Credit":
        payment_status = "Pending"
    else:
        payment_status = "Paid"

    # Validate credit limit if credit sale
    if data.PaymentMode == "Credit" and data.CustomerID:
        customer = db.query(Customer).filter(Customer.CustomerID == data.CustomerID).first()
        if customer and customer.CreditLimit > 0:
            # Calculate current outstanding
            from sqlalchemy import func
            outstanding = db.query(func.coalesce(func.sum(SaleInvoice.NetAmount), 0)).filter(
                SaleInvoice.CustomerID == data.CustomerID,
                SaleInvoice.PaymentStatus.in_(["Pending", "Partial"])
            ).scalar() or Decimal("0.00")

            paid = db.query(func.coalesce(func.sum(Payment.Amount), 0)).filter(
                Payment.ReferenceType == "Sale",
                Payment.ReferenceID.in_(
                    db.query(SaleInvoice.InvoiceID).filter(
                        SaleInvoice.CustomerID == data.CustomerID,
                        SaleInvoice.PaymentStatus.in_(["Pending", "Partial"])
                    )
                )
            ).scalar() or Decimal("0.00")

            current_outstanding = outstanding - paid
            if current_outstanding + net_amount > customer.CreditLimit:
                raise ValueError(
                    f"Credit limit exceeded. Limit: ₹{customer.CreditLimit}, "
                    f"Outstanding: ₹{current_outstanding}, New sale: ₹{net_amount}"
                )

    # Create invoice
    invoice = SaleInvoice(
        CustomerID=data.CustomerID,
        InvoiceDate=datetime.now(),
        TotalAmount=total,
        DiscountAmount=data.DiscountAmount or Decimal("0.00"),
        NetAmount=net_amount,
        PaymentStatus=payment_status,
        PaymentMode=data.PaymentMode,
        Notes=data.Notes,
    )
    db.add(invoice)
    db.flush()

    # Create sale items and consume stock (FIFO)
    for item_data in sale_items:
        sale_item = SaleItem(InvoiceID=invoice.InvoiceID, **item_data)
        db.add(sale_item)
        consume_stock_fifo(db, item_data["VariantID"], item_data["Quantity"], "SaleInvoice", invoice.InvoiceID)

    # Record payment if not credit
    if data.PaymentMode != "Credit":
        payment = Payment(
            ReferenceType="Sale",
            ReferenceID=invoice.InvoiceID,
            Amount=net_amount,
            PaymentDate=datetime.now(),
            Mode=data.PaymentMode,
        )
        db.add(payment)

    db.commit()
    db.refresh(invoice)
    return invoice
