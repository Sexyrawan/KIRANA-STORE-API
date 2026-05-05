-- ============================================
-- KIRANA STORE INVENTORY MANAGEMENT SYSTEM
-- MySQL 8.0 Schema
-- ============================================

DROP DATABASE IF EXISTS kirana_store;
CREATE DATABASE kirana_store CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE kirana_store;

-- ============================================
-- 1. CATEGORY (hierarchical)
-- ============================================
CREATE TABLE Category (
    CategoryID INT AUTO_INCREMENT PRIMARY KEY,
    CategoryName VARCHAR(100) NOT NULL,
    ParentCategoryID INT DEFAULT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_category_parent FOREIGN KEY (ParentCategoryID) 
        REFERENCES Category(CategoryID) ON DELETE RESTRICT ON UPDATE CASCADE,
    -- Self-reference check enforced in application layer
    INDEX idx_category_parent (ParentCategoryID),
    INDEX idx_category_name (CategoryName)
) ENGINE=InnoDB;

-- ============================================
-- 2. BRAND (hierarchical)
-- ============================================
CREATE TABLE Brand (
    BrandID INT AUTO_INCREMENT PRIMARY KEY,
    BrandName VARCHAR(100) NOT NULL,
    ParentBrandID INT DEFAULT NULL,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_brand_parent FOREIGN KEY (ParentBrandID) 
        REFERENCES Brand(BrandID) ON DELETE RESTRICT ON UPDATE CASCADE,
    -- Self-reference check enforced in application layer
    INDEX idx_brand_parent (ParentBrandID),
    INDEX idx_brand_name (BrandName)
) ENGINE=InnoDB;

-- ============================================
-- 3. SUPPLIER
-- ============================================
CREATE TABLE Supplier (
    SupplierID INT AUTO_INCREMENT PRIMARY KEY,
    SupplierName VARCHAR(150) NOT NULL,
    GSTIN VARCHAR(15) DEFAULT NULL,
    Phone VARCHAR(15) NOT NULL,
    Email VARCHAR(100) DEFAULT NULL,
    Address TEXT,
    PaymentTerms VARCHAR(100) DEFAULT 'Net 30',
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_supplier_name (SupplierName),
    INDEX idx_supplier_gstin (GSTIN)
) ENGINE=InnoDB;

-- ============================================
-- 4. CUSTOMER
-- ============================================
CREATE TABLE Customer (
    CustomerID INT AUTO_INCREMENT PRIMARY KEY,
    CustomerName VARCHAR(150) NOT NULL,
    Phone VARCHAR(15) NOT NULL UNIQUE,
    Address TEXT,
    CreditLimit DECIMAL(10,2) DEFAULT 0.00,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_customer_name (CustomerName),
    INDEX idx_customer_phone (Phone)
) ENGINE=InnoDB;

-- ============================================
-- 5. PRODUCT
-- ============================================
CREATE TABLE Product (
    ProductID INT AUTO_INCREMENT PRIMARY KEY,
    ProductName VARCHAR(200) NOT NULL,
    BrandID INT NOT NULL,
    CategoryID INT NOT NULL,
    DefaultUnit VARCHAR(20) DEFAULT 'pcs',
    ReorderLevel INT DEFAULT 10,
    IsActive TINYINT(1) DEFAULT 1,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_product_brand FOREIGN KEY (BrandID) 
        REFERENCES Brand(BrandID) ON DELETE RESTRICT,
    CONSTRAINT fk_product_category FOREIGN KEY (CategoryID) 
        REFERENCES Category(CategoryID) ON DELETE RESTRICT,
    INDEX idx_product_name (ProductName),
    INDEX idx_product_brand (BrandID),
    INDEX idx_product_category (CategoryID)
) ENGINE=InnoDB;

-- ============================================
-- 6. PRODUCT VARIANT
-- ============================================
CREATE TABLE ProductVariant (
    VariantID INT AUTO_INCREMENT PRIMARY KEY,
    ProductID INT NOT NULL,
    Size DECIMAL(10,2) NOT NULL,
    Unit VARCHAR(20) NOT NULL,
    MRP DECIMAL(10,2) NOT NULL,
    SellingPrice DECIMAL(10,2) NOT NULL,
    StockQuantity INT DEFAULT 0,
    ReorderLevel INT DEFAULT 5,
    SKU VARCHAR(50) NOT NULL UNIQUE,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_variant_product FOREIGN KEY (ProductID) 
        REFERENCES Product(ProductID) ON DELETE RESTRICT,
    INDEX idx_variant_product (ProductID),
    INDEX idx_variant_sku (SKU)
) ENGINE=InnoDB;

-- ============================================
-- 7. BATCH
-- ============================================
CREATE TABLE Batch (
    BatchID INT AUTO_INCREMENT PRIMARY KEY,
    BatchNo VARCHAR(50) NOT NULL UNIQUE,
    VariantID INT NOT NULL,
    SupplierID INT NOT NULL,
    ManufactureDate DATE DEFAULT NULL,
    ExpiryDate DATE DEFAULT NULL,
    PurchasePrice DECIMAL(10,2) NOT NULL,
    QuantityReceived INT NOT NULL DEFAULT 0,
    QuantityRemaining INT NOT NULL DEFAULT 0,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_batch_variant FOREIGN KEY (VariantID) 
        REFERENCES ProductVariant(VariantID) ON DELETE RESTRICT,
    CONSTRAINT fk_batch_supplier FOREIGN KEY (SupplierID) 
        REFERENCES Supplier(SupplierID) ON DELETE RESTRICT,
    INDEX idx_batch_variant (VariantID),
    INDEX idx_batch_supplier (SupplierID),
    INDEX idx_batch_expiry (ExpiryDate),
    INDEX idx_batch_no (BatchNo)
) ENGINE=InnoDB;

-- ============================================
-- 8. PURCHASE ORDER
-- ============================================
CREATE TABLE PurchaseOrder (
    PurchaseOrderID INT AUTO_INCREMENT PRIMARY KEY,
    SupplierID INT NOT NULL,
    OrderDate DATE NOT NULL,
    ExpectedDelivery DATE DEFAULT NULL,
    Status ENUM('Pending','Received','Cancelled') DEFAULT 'Pending',
    TotalAmount DECIMAL(12,2) DEFAULT 0.00,
    Notes TEXT,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_po_supplier FOREIGN KEY (SupplierID) 
        REFERENCES Supplier(SupplierID) ON DELETE RESTRICT,
    INDEX idx_po_supplier (SupplierID),
    INDEX idx_po_status (Status),
    INDEX idx_po_date (OrderDate)
) ENGINE=InnoDB;

-- ============================================
-- 9. PURCHASE ITEM
-- ============================================
CREATE TABLE PurchaseItem (
    PurchaseItemID INT AUTO_INCREMENT PRIMARY KEY,
    PurchaseOrderID INT NOT NULL,
    VariantID INT NOT NULL,
    BatchID INT DEFAULT NULL,
    Quantity INT NOT NULL,
    UnitPrice DECIMAL(10,2) NOT NULL,
    CONSTRAINT fk_pi_po FOREIGN KEY (PurchaseOrderID) 
        REFERENCES PurchaseOrder(PurchaseOrderID) ON DELETE RESTRICT,
    CONSTRAINT fk_pi_variant FOREIGN KEY (VariantID) 
        REFERENCES ProductVariant(VariantID) ON DELETE RESTRICT,
    CONSTRAINT fk_pi_batch FOREIGN KEY (BatchID) 
        REFERENCES Batch(BatchID) ON DELETE RESTRICT,
    INDEX idx_pi_po (PurchaseOrderID),
    INDEX idx_pi_variant (VariantID),
    INDEX idx_pi_batch (BatchID)
) ENGINE=InnoDB;

-- ============================================
-- 10. SALE INVOICE
-- ============================================
CREATE TABLE SaleInvoice (
    InvoiceID INT AUTO_INCREMENT PRIMARY KEY,
    CustomerID INT DEFAULT NULL,
    InvoiceDate DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    TotalAmount DECIMAL(12,2) DEFAULT 0.00,
    DiscountAmount DECIMAL(10,2) DEFAULT 0.00,
    NetAmount DECIMAL(12,2) DEFAULT 0.00,
    PaymentStatus ENUM('Pending','Partial','Paid') DEFAULT 'Pending',
    PaymentMode ENUM('Cash','UPI','Card','Credit') DEFAULT 'Cash',
    Notes TEXT,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sale_customer FOREIGN KEY (CustomerID) 
        REFERENCES Customer(CustomerID) ON DELETE RESTRICT,
    INDEX idx_sale_customer (CustomerID),
    INDEX idx_sale_date (InvoiceDate),
    INDEX idx_sale_status (PaymentStatus)
) ENGINE=InnoDB;

-- ============================================
-- 11. SALE ITEM
-- ============================================
CREATE TABLE SaleItem (
    SaleItemID INT AUTO_INCREMENT PRIMARY KEY,
    InvoiceID INT NOT NULL,
    VariantID INT NOT NULL,
    Quantity INT NOT NULL,
    SalePrice DECIMAL(10,2) NOT NULL,
    Discount DECIMAL(10,2) DEFAULT 0.00,
    LineTotal DECIMAL(12,2) NOT NULL,
    CONSTRAINT fk_si_invoice FOREIGN KEY (InvoiceID) 
        REFERENCES SaleInvoice(InvoiceID) ON DELETE RESTRICT,
    CONSTRAINT fk_si_variant FOREIGN KEY (VariantID) 
        REFERENCES ProductVariant(VariantID) ON DELETE RESTRICT,
    INDEX idx_si_invoice (InvoiceID),
    INDEX idx_si_variant (VariantID)
) ENGINE=InnoDB;

-- ============================================
-- 12. INVENTORY TRANSACTION
-- ============================================
CREATE TABLE InventoryTransaction (
    TransactionID INT AUTO_INCREMENT PRIMARY KEY,
    VariantID INT NOT NULL,
    BatchID INT DEFAULT NULL,
    TransactionDate DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Type ENUM('Purchase','Sale','Return','Adjustment') NOT NULL,
    Quantity INT NOT NULL,
    ReferenceType ENUM('PurchaseOrder','SaleInvoice','Manual') DEFAULT 'Manual',
    ReferenceID INT DEFAULT NULL,
    Notes TEXT,
    CONSTRAINT fk_it_variant FOREIGN KEY (VariantID) 
        REFERENCES ProductVariant(VariantID) ON DELETE RESTRICT,
    CONSTRAINT fk_it_batch FOREIGN KEY (BatchID) 
        REFERENCES Batch(BatchID) ON DELETE RESTRICT,
    INDEX idx_it_variant (VariantID),
    INDEX idx_it_batch (BatchID),
    INDEX idx_it_date (TransactionDate),
    INDEX idx_it_type (Type)
) ENGINE=InnoDB;

-- ============================================
-- 13. PAYMENT
-- ============================================
CREATE TABLE Payment (
    PaymentID INT AUTO_INCREMENT PRIMARY KEY,
    ReferenceType ENUM('Sale','Purchase') NOT NULL,
    ReferenceID INT NOT NULL,
    Amount DECIMAL(12,2) NOT NULL,
    PaymentDate DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    Mode ENUM('Cash','UPI','Card','Cheque') NOT NULL DEFAULT 'Cash',
    Notes TEXT,
    CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_payment_ref (ReferenceType, ReferenceID),
    INDEX idx_payment_date (PaymentDate)
) ENGINE=InnoDB;

-- ============================================
-- STORED PROCEDURE: Low Stock Variants
-- ============================================
DELIMITER //
CREATE PROCEDURE sp_GetLowStockVariants()
BEGIN
    SELECT pv.VariantID, p.ProductName, pv.Size, pv.Unit, pv.SKU,
           pv.StockQuantity, pv.ReorderLevel
    FROM ProductVariant pv
    JOIN Product p ON pv.ProductID = p.ProductID
    WHERE pv.StockQuantity < pv.ReorderLevel
    ORDER BY (pv.ReorderLevel - pv.StockQuantity) DESC;
END //
DELIMITER ;

-- ============================================
-- VIEW: Customer Outstanding
-- ============================================
CREATE VIEW vw_CustomerOutstanding AS
SELECT 
    c.CustomerID, c.CustomerName, c.Phone, c.CreditLimit,
    COALESCE(SUM(CASE WHEN si.PaymentStatus IN ('Pending','Partial') 
        THEN si.NetAmount - COALESCE(paid.TotalPaid, 0) ELSE 0 END), 0) AS OutstandingAmount
FROM Customer c
LEFT JOIN SaleInvoice si ON c.CustomerID = si.CustomerID
LEFT JOIN (
    SELECT ReferenceID, SUM(Amount) AS TotalPaid 
    FROM Payment WHERE ReferenceType = 'Sale' GROUP BY ReferenceID
) paid ON si.InvoiceID = paid.ReferenceID
GROUP BY c.CustomerID, c.CustomerName, c.Phone, c.CreditLimit;

-- ============================================
-- SAMPLE DATA
-- ============================================

-- Categories (hierarchical)
INSERT INTO Category (CategoryID, CategoryName, ParentCategoryID) VALUES
(1, 'Grocery', NULL),
(2, 'Beverages', NULL),
(3, 'Personal Care', NULL),
(4, 'Dairy', NULL),
(5, 'Grains', 1),
(6, 'Spices', 1),
(7, 'Oils & Ghee', 1),
(8, 'Rice', 5),
(9, 'Dal & Pulses', 5),
(10, 'Basmati Rice', 8),
(11, 'Tea', 2),
(12, 'Coffee', 2),
(13, 'Soft Drinks', 2),
(14, 'Soap', 3),
(15, 'Shampoo', 3),
(16, 'Milk', 4),
(17, 'Butter & Cheese', 4);

-- Brands (hierarchical)
INSERT INTO Brand (BrandID, BrandName, ParentBrandID) VALUES
(1, 'Dabur', NULL),
(2, 'Nestlé', NULL),
(3, 'Amul', NULL),
(4, 'Patanjali', NULL),
(5, 'Hindustan Unilever', NULL),
(6, 'ITC', NULL),
(7, 'Tata', NULL),
(8, 'Daawat', 1),
(9, 'Réal', 1),
(10, 'Nescafé', 2),
(11, 'Maggi', 2),
(12, 'Amul Taaza', 3),
(13, 'Aashirvaad', 6),
(14, 'Sunfeast', 6),
(15, 'Tata Salt', 7),
(16, 'Tata Tea', 7),
(17, 'Fortune', NULL),
(18, 'MDH', NULL),
(19, 'Surf Excel', 5),
(20, 'Lux', 5);

-- Suppliers
INSERT INTO Supplier (SupplierID, SupplierName, GSTIN, Phone, Email, Address, PaymentTerms) VALUES
(1, 'Patanjali Foods Pvt Ltd', '09AAACR5055K1Z5', '9876543210', 'supply@patanjali.com', 'Haridwar, Uttarakhand', 'Net 30'),
(2, 'Nestlé India Ltd', '27AAACN2345M1ZA', '9876543211', 'orders@nestle.in', 'Gurgaon, Haryana', 'Net 45'),
(3, 'Amul Dairy', '24AAAMG1234F1ZX', '9876543212', 'supply@amul.coop', 'Anand, Gujarat', 'Net 15'),
(4, 'ITC Limited', '33AABCI5765P1ZB', '9876543213', 'wholesale@itc.in', 'Kolkata, West Bengal', 'Net 30'),
(5, 'Fortune Oils Distributors', '07AADCF9087K1ZQ', '9876543214', 'sales@fortune.com', 'Delhi NCR', 'Net 30'),
(6, 'MDH Spices Distributor', '07AAACM4321L1ZP', '9876543215', 'orders@mdh.in', 'Karol Bagh, Delhi', 'Net 15');

-- Customers
INSERT INTO Customer (CustomerID, CustomerName, Phone, Address, CreditLimit) VALUES
(1, 'Ramesh Kumar', '9998887770', 'B-12, Sector 5, Noida', 5000.00),
(2, 'Sita Devi', '9998887771', 'House 45, MG Road, Delhi', 0.00),
(3, 'Mohan Lal Sharma', '9998887772', 'Shop 3, Chandni Chowk, Delhi', 10000.00),
(4, 'Priya Singh', '9998887773', 'Flat 201, Vaishali, Ghaziabad', 3000.00),
(5, 'Ajay Verma', '9998887774', 'Village Ramnagar, UP', 2000.00);

-- Products
INSERT INTO Product (ProductID, ProductName, BrandID, CategoryID, DefaultUnit, ReorderLevel, IsActive) VALUES
(1, 'Daawat Super Basmati Rice', 8, 10, 'kg', 10, 1),
(2, 'Fortune Sunflower Oil', 17, 7, 'ltr', 5, 1),
(3, 'Amul Taaza Toned Milk', 12, 16, 'ltr', 20, 1),
(4, 'Tata Salt', 15, 6, 'kg', 15, 1),
(5, 'Nescafé Classic Coffee', 10, 12, 'g', 10, 1),
(6, 'Maggi 2-Minute Noodles', 11, 1, 'pcs', 20, 1),
(7, 'MDH Chana Masala', 18, 6, 'g', 10, 1),
(8, 'Aashirvaad Atta', 13, 5, 'kg', 10, 1),
(9, 'Tata Tea Gold', 16, 11, 'g', 10, 1),
(10, 'Surf Excel Detergent', 19, 3, 'kg', 8, 1),
(11, 'Amul Butter', 3, 17, 'g', 15, 1),
(12, 'Lux Soap', 20, 14, 'g', 20, 1);

-- Product Variants
INSERT INTO ProductVariant (VariantID, ProductID, Size, Unit, MRP, SellingPrice, StockQuantity, ReorderLevel, SKU) VALUES
(1, 1, 1.00, 'kg', 180.00, 170.00, 50, 10, 'DAWAT-BAS-1KG'),
(2, 1, 5.00, 'kg', 850.00, 820.00, 30, 5, 'DAWAT-BAS-5KG'),
(3, 1, 26.00, 'kg', 4200.00, 4000.00, 10, 3, 'DAWAT-BAS-26KG'),
(4, 2, 1.00, 'ltr', 155.00, 148.00, 40, 10, 'FORT-SUN-1L'),
(5, 2, 5.00, 'ltr', 720.00, 690.00, 15, 5, 'FORT-SUN-5L'),
(6, 3, 0.50, 'ltr', 28.00, 27.00, 100, 30, 'AMUL-TZ-500ML'),
(7, 3, 1.00, 'ltr', 54.00, 52.00, 80, 20, 'AMUL-TZ-1L'),
(8, 4, 1.00, 'kg', 28.00, 26.00, 60, 15, 'TATA-SALT-1KG'),
(9, 5, 50.00, 'g', 125.00, 118.00, 25, 10, 'NESC-CLS-50G'),
(10, 5, 100.00, 'g', 235.00, 220.00, 20, 8, 'NESC-CLS-100G'),
(11, 6, 1.00, 'pcs', 14.00, 13.00, 200, 50, 'MAGGI-2M-SINGLE'),
(12, 6, 4.00, 'pcs', 52.00, 48.00, 80, 20, 'MAGGI-2M-4PACK'),
(13, 7, 100.00, 'g', 72.00, 68.00, 35, 10, 'MDH-CM-100G'),
(14, 8, 5.00, 'kg', 280.00, 265.00, 25, 8, 'AASH-ATTA-5KG'),
(15, 8, 10.00, 'kg', 540.00, 510.00, 15, 5, 'AASH-ATTA-10KG'),
(16, 9, 250.00, 'g', 150.00, 142.00, 30, 10, 'TATA-TEA-250G'),
(17, 9, 500.00, 'g', 285.00, 270.00, 20, 8, 'TATA-TEA-500G'),
(18, 10, 1.00, 'kg', 135.00, 128.00, 25, 8, 'SURF-EX-1KG'),
(19, 11, 100.00, 'g', 56.00, 53.00, 50, 15, 'AMUL-BTR-100G'),
(20, 11, 500.00, 'g', 270.00, 258.00, 20, 8, 'AMUL-BTR-500G'),
(21, 12, 100.00, 'g', 42.00, 38.00, 80, 20, 'LUX-SOAP-100G');

-- Batches
INSERT INTO Batch (BatchID, BatchNo, VariantID, SupplierID, ManufactureDate, ExpiryDate, PurchasePrice, QuantityReceived, QuantityRemaining) VALUES
(1, 'BATCH-2025-001', 1, 4, '2025-01-15', '2026-01-15', 155.00, 50, 50),
(2, 'BATCH-2025-002', 2, 4, '2025-01-15', '2026-01-15', 750.00, 30, 30),
(3, 'BATCH-2025-003', 3, 4, '2025-02-01', '2026-02-01', 3600.00, 10, 10),
(4, 'BATCH-2025-004', 4, 5, '2025-03-01', '2026-03-01', 130.00, 40, 40),
(5, 'BATCH-2025-005', 5, 5, '2025-03-01', '2026-03-01', 620.00, 15, 15),
(6, 'BATCH-2025-006', 6, 3, '2025-04-01', '2025-04-10', 22.00, 100, 100),
(7, 'BATCH-2025-007', 7, 3, '2025-04-01', '2025-04-10', 42.00, 80, 80),
(8, 'BATCH-2025-008', 8, 4, '2025-02-01', '2027-02-01', 22.00, 60, 60),
(9, 'BATCH-2025-009', 9, 2, '2025-01-01', '2026-07-01', 100.00, 25, 25),
(10, 'BATCH-2025-010', 11, 2, '2025-03-01', '2025-09-01', 10.00, 200, 200),
(11, 'BATCH-2025-011', 14, 4, '2025-02-15', '2026-02-15', 230.00, 25, 25),
(12, 'BATCH-2025-012', 19, 3, '2025-04-01', '2025-07-01', 45.00, 50, 50);

-- Purchase Orders
INSERT INTO PurchaseOrder (PurchaseOrderID, SupplierID, OrderDate, ExpectedDelivery, Status, TotalAmount) VALUES
(1, 4, '2025-01-10', '2025-01-15', 'Received', 35750.00),
(2, 5, '2025-02-28', '2025-03-05', 'Received', 14500.00),
(3, 3, '2025-03-28', '2025-04-01', 'Received', 5560.00),
(4, 2, '2025-01-01', '2025-01-05', 'Received', 4500.00);

-- Purchase Items
INSERT INTO PurchaseItem (PurchaseOrderID, VariantID, BatchID, Quantity, UnitPrice) VALUES
(1, 1, 1, 50, 155.00),
(1, 2, 2, 30, 750.00),
(2, 4, 4, 40, 130.00),
(2, 5, 5, 15, 620.00),
(3, 6, 6, 100, 22.00),
(3, 7, 7, 80, 42.00),
(4, 9, 9, 25, 100.00),
(4, 11, 10, 200, 10.00);

-- Sale Invoices
INSERT INTO SaleInvoice (InvoiceID, CustomerID, InvoiceDate, TotalAmount, DiscountAmount, NetAmount, PaymentStatus, PaymentMode) VALUES
(1, 1, '2025-04-01 10:30:00', 510.00, 10.00, 500.00, 'Paid', 'Cash'),
(2, 3, '2025-04-01 14:00:00', 1640.00, 0.00, 1640.00, 'Pending', 'Credit'),
(3, 2, '2025-04-02 09:15:00', 170.00, 0.00, 170.00, 'Paid', 'UPI'),
(4, 1, '2025-04-03 11:00:00', 296.00, 0.00, 296.00, 'Partial', 'Credit');

-- Sale Items
INSERT INTO SaleItem (InvoiceID, VariantID, Quantity, SalePrice, Discount, LineTotal) VALUES
(1, 1, 3, 170.00, 10.00, 500.00),
(2, 2, 2, 820.00, 0.00, 1640.00),
(3, 1, 1, 170.00, 0.00, 170.00),
(4, 4, 2, 148.00, 0.00, 296.00);

-- Payments
INSERT INTO Payment (ReferenceType, ReferenceID, Amount, PaymentDate, Mode) VALUES
('Sale', 1, 500.00, '2025-04-01 10:30:00', 'Cash'),
('Sale', 3, 170.00, '2025-04-02 09:15:00', 'UPI'),
('Sale', 4, 150.00, '2025-04-03 11:00:00', 'Cash');

-- Inventory Transactions
INSERT INTO InventoryTransaction (VariantID, BatchID, TransactionDate, Type, Quantity, ReferenceType, ReferenceID) VALUES
(1, 1, '2025-01-15 10:00:00', 'Purchase', 50, 'PurchaseOrder', 1),
(2, 2, '2025-01-15 10:00:00', 'Purchase', 30, 'PurchaseOrder', 1),
(4, 4, '2025-03-05 10:00:00', 'Purchase', 40, 'PurchaseOrder', 2),
(1, 1, '2025-04-01 10:30:00', 'Sale', -3, 'SaleInvoice', 1),
(2, 2, '2025-04-01 14:00:00', 'Sale', -2, 'SaleInvoice', 2),
(1, 1, '2025-04-02 09:15:00', 'Sale', -1, 'SaleInvoice', 3),
(4, 4, '2025-04-03 11:00:00', 'Sale', -2, 'SaleInvoice', 4);
