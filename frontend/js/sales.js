// ===== SALES PAGE =====
async function renderSales() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `<div class="animate-in">
        <div class="panel-header" style="margin-bottom:20px">
            <h3 class="panel-title">Sales Invoices</h3>
            <button class="btn btn-primary" onclick="openNewSale()"><i class="fas fa-plus"></i> New Sale</button>
        </div>
        <div class="glass-panel" style="padding:0;overflow:hidden">
            <table class="data-table"><thead><tr><th>Invoice</th><th>Customer</th><th>Date</th><th>Amount</th><th>Status</th><th>Mode</th><th>Actions</th></tr></thead>
                <tbody id="salesBody"><tr><td colspan="7"><div class="skeleton" style="height:150px"></div></td></tr></tbody>
            </table>
        </div>
    </div>`;
    loadSales();
}

async function loadSales() {
    try {
        const sales = await api('/sales/');
        const body = document.getElementById('salesBody');
        if (sales.length === 0) { body.innerHTML = '<tr><td colspan="7" style="text-align:center;padding:40px;color:var(--text-muted)">No sales yet</td></tr>'; return; }
        body.innerHTML = sales.map(s => `<tr>
            <td><strong>#INV-${s.InvoiceID}</strong></td>
            <td>${s.CustomerName}</td>
            <td>${formatDate(s.InvoiceDate)}</td>
            <td>${formatINR(s.NetAmount)}</td>
            <td><span class="badge ${getBadgeClass(s.PaymentStatus)}">${s.PaymentStatus}</span></td>
            <td>${s.PaymentMode}</td>
            <td>
                <button class="btn-icon" onclick="viewSale(${s.InvoiceID})"><i class="fas fa-eye"></i></button>
                ${s.PaymentStatus !== 'Paid' ? `<button class="btn-icon" onclick="recordPayment(${s.InvoiceID},${s.NetAmount})"><i class="fas fa-rupee-sign" style="color:var(--green)"></i></button>` : ''}
            </td>
        </tr>`).join('');
    } catch(e) { showToast('Error loading sales','error'); }
}

async function openNewSale() {
    if (appData.customers.length === 0) await preloadData();
    const variants = await api('/variants/');
    const custOpts = '<option value="">Walk-in Customer</option>' + appData.customers.map(c => `<option value="${c.CustomerID}">${c.CustomerName} (${c.Phone})</option>`).join('');
    const varOpts = variants.map(v => `<option value="${v.VariantID}" data-price="${v.SellingPrice}">${v.ProductName || v.SKU} — ${v.Size}${v.Unit} @ ${formatINR(v.SellingPrice)} [Stock: ${v.StockQuantity}]</option>`).join('');

    openModal('New Sale Invoice', `
        <div class="form-row">
            <div class="form-group"><label class="form-label">Customer</label><select id="sCustomer">${custOpts}</select></div>
            <div class="form-group"><label class="form-label">Payment Mode</label><select id="sPayMode"><option>Cash</option><option>UPI</option><option>Card</option><option>Credit</option></select></div>
        </div>
        <hr style="border-color:var(--border);margin:16px 0">
        <h4 style="margin-bottom:12px">Items</h4>
        <div id="saleItems">
            <div class="sale-item" style="background:var(--bg-card);padding:12px;border-radius:8px;margin-bottom:10px">
                <div class="form-row">
                    <div class="form-group"><label class="form-label">Product</label><select class="si-variant" onchange="updateSalePrice(this)">${varOpts}</select></div>
                    <div class="form-group"><label class="form-label">Qty</label><input type="number" class="si-qty" value="1" min="1"></div>
                </div>
                <div class="form-row">
                    <div class="form-group"><label class="form-label">Sale Price (₹)</label><input type="number" class="si-price" step="0.01"></div>
                    <div class="form-group"><label class="form-label">Discount (₹)</label><input type="number" class="si-disc" value="0" step="0.01"></div>
                </div>
            </div>
        </div>
        <button class="btn btn-sm btn-secondary" onclick="addSaleItem()" style="margin-top:8px"><i class="fas fa-plus"></i> Add Item</button>
        <div class="form-group" style="margin-top:16px"><label class="form-label">Overall Discount (₹)</label><input type="number" id="sDiscount" value="0" step="0.01"></div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="saveSale()">Create Invoice</button>`
    );
    // Auto-fill first price
    const firstSelect = document.querySelector('.si-variant');
    if (firstSelect) updateSalePrice(firstSelect);
}

function updateSalePrice(sel) {
    const price = sel.selectedOptions[0]?.dataset?.price || 0;
    sel.closest('.sale-item').querySelector('.si-price').value = price;
}

function addSaleItem() {
    const container = document.getElementById('saleItems');
    const first = container.querySelector('.sale-item');
    const clone = first.cloneNode(true);
    clone.querySelector('.si-qty').value = 1;
    clone.querySelector('.si-disc').value = 0;
    container.appendChild(clone);
}

async function saveSale() {
    const itemEls = document.querySelectorAll('.sale-item');
    const items = Array.from(itemEls).map(el => ({
        VariantID: parseInt(el.querySelector('.si-variant').value),
        Quantity: parseInt(el.querySelector('.si-qty').value),
        SalePrice: parseFloat(el.querySelector('.si-price').value),
        Discount: parseFloat(el.querySelector('.si-disc').value) || 0,
    }));
    const custVal = document.getElementById('sCustomer').value;
    try {
        await api('/sales/', { method: 'POST', body: {
            CustomerID: custVal ? parseInt(custVal) : null,
            PaymentMode: document.getElementById('sPayMode').value,
            DiscountAmount: parseFloat(document.getElementById('sDiscount').value) || 0,
            items,
        }});
        closeModal(); showToast('Sale invoice created!'); loadSales();
    } catch(e) { showToast(e.message,'error'); }
}

async function viewSale(id) {
    const s = await api(`/sales/${id}`);
    openModal(`Invoice #INV-${id}`, `
        <p><strong>Customer:</strong> ${s.CustomerName}</p>
        <p><strong>Date:</strong> ${formatDate(s.InvoiceDate)}</p>
        <p><strong>Status:</strong> <span class="badge ${getBadgeClass(s.PaymentStatus)}">${s.PaymentStatus}</span></p>
        <p><strong>Mode:</strong> ${s.PaymentMode}</p>
        <hr style="border-color:var(--border);margin:12px 0">
        <table class="data-table"><thead><tr><th>Variant</th><th>Qty</th><th>Price</th><th>Disc</th><th>Total</th></tr></thead><tbody>
            ${s.items.map(i => `<tr><td>${i.VariantID}</td><td>${i.Quantity}</td><td>${formatINR(i.SalePrice)}</td><td>${formatINR(i.Discount)}</td><td>${formatINR(i.LineTotal)}</td></tr>`).join('')}
        </tbody></table>
        <div style="text-align:right;margin-top:12px;font-size:1.1rem"><strong>Net: ${formatINR(s.NetAmount)}</strong></div>`, '');
}

function recordPayment(invoiceId, netAmount) {
    openModal('Record Payment', `
        <div class="form-group"><label class="form-label">Amount (₹)</label><input type="number" id="payAmount" step="0.01" value="${netAmount}"></div>
        <div class="form-group"><label class="form-label">Mode</label><select id="payMode"><option>Cash</option><option>UPI</option><option>Card</option><option>Cheque</option></select></div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="savePayment(${invoiceId})">Record</button>`
    );
}

async function savePayment(invoiceId) {
    try {
        await api('/payments/', { method: 'POST', body: {
            ReferenceType: 'Sale', ReferenceID: invoiceId,
            Amount: parseFloat(document.getElementById('payAmount').value),
            Mode: document.getElementById('payMode').value,
        }});
        closeModal(); showToast('Payment recorded!'); loadSales();
    } catch(e) { showToast(e.message,'error'); }
}
