// ===== PURCHASES PAGE =====
async function renderPurchases() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `<div class="animate-in">
        <div class="panel-header" style="margin-bottom:20px">
            <h3 class="panel-title">Purchase Orders</h3>
            <button class="btn btn-primary" onclick="openNewPurchase()"><i class="fas fa-plus"></i> New Purchase Order</button>
        </div>
        <div class="glass-panel" style="padding:0;overflow:hidden">
            <table class="data-table"><thead><tr><th>PO #</th><th>Supplier</th><th>Date</th><th>Total</th><th>Status</th><th>Actions</th></tr></thead>
                <tbody id="purchasesBody"><tr><td colspan="6"><div class="skeleton" style="height:150px"></div></td></tr></tbody>
            </table>
        </div>
    </div>`;
    loadPurchases();
}

async function loadPurchases() {
    try {
        const orders = await api('/purchases/');
        const body = document.getElementById('purchasesBody');
        if (orders.length === 0) { body.innerHTML = '<tr><td colspan="6" style="text-align:center;padding:40px;color:var(--text-muted)">No purchase orders</td></tr>'; return; }
        body.innerHTML = orders.map(po => `<tr>
            <td><strong>#PO-${po.PurchaseOrderID}</strong></td>
            <td>${po.SupplierName || '-'}</td>
            <td>${formatDate(po.OrderDate)}</td>
            <td>${formatINR(po.TotalAmount)}</td>
            <td><span class="badge ${getBadgeClass(po.Status)}">${po.Status}</span></td>
            <td><button class="btn-icon" onclick="viewPurchase(${po.PurchaseOrderID})"><i class="fas fa-eye"></i></button></td>
        </tr>`).join('');
    } catch(e) { showToast('Error loading purchases','error'); }
}

async function openNewPurchase() {
    if (appData.suppliers.length === 0) await preloadData();
    const variants = await api('/variants/');
    const supplierOpts = appData.suppliers.map(s => `<option value="${s.SupplierID}">${s.SupplierName}</option>`).join('');
    const variantOpts = variants.map(v => `<option value="${v.VariantID}">${v.ProductName || v.SKU} — ${v.Size}${v.Unit} (${v.SKU})</option>`).join('');

    openModal('New Purchase Order', `
        <div class="form-row">
            <div class="form-group"><label class="form-label">Supplier</label><select id="poSupplier">${supplierOpts}</select></div>
            <div class="form-group"><label class="form-label">Order Date</label><input type="date" id="poDate" value="${new Date().toISOString().split('T')[0]}"></div>
        </div>
        <div class="form-group"><label class="form-label">Expected Delivery</label><input type="date" id="poDelivery"></div>
        <hr style="border-color:var(--border);margin:16px 0">
        <h4 style="margin-bottom:12px">Items</h4>
        <div id="poItems">
            <div class="po-item" style="background:var(--bg-card);padding:12px;border-radius:8px;margin-bottom:10px">
                <div class="form-row" style="margin-bottom:8px">
                    <div class="form-group"><label class="form-label">Variant</label><select class="pi-variant">${variantOpts}</select></div>
                    <div class="form-group"><label class="form-label">Quantity</label><input type="number" class="pi-qty" value="1"></div>
                </div>
                <div class="form-row" style="margin-bottom:8px">
                    <div class="form-group"><label class="form-label">Unit Price (₹)</label><input type="number" class="pi-price" step="0.01"></div>
                    <div class="form-group"><label class="form-label">Batch No</label><input type="text" class="pi-batch" value="BATCH-${Date.now()}"></div>
                </div>
                <div class="form-row">
                    <div class="form-group"><label class="form-label">Mfg Date</label><input type="date" class="pi-mfg"></div>
                    <div class="form-group"><label class="form-label">Expiry Date</label><input type="date" class="pi-exp"></div>
                </div>
            </div>
        </div>
        <button class="btn btn-sm btn-secondary" onclick="addPOItem()" style="margin-top:8px"><i class="fas fa-plus"></i> Add Item</button>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="savePurchase()">Create & Receive</button>`
    );
}

function addPOItem() {
    const container = document.getElementById('poItems');
    const first = container.querySelector('.po-item');
    const clone = first.cloneNode(true);
    clone.querySelector('.pi-batch').value = 'BATCH-' + Date.now();
    container.appendChild(clone);
}

async function savePurchase() {
    const itemEls = document.querySelectorAll('.po-item');
    const items = Array.from(itemEls).map(el => ({
        VariantID: parseInt(el.querySelector('.pi-variant').value),
        Quantity: parseInt(el.querySelector('.pi-qty').value),
        UnitPrice: parseFloat(el.querySelector('.pi-price').value),
        BatchNo: el.querySelector('.pi-batch').value,
        ManufactureDate: el.querySelector('.pi-mfg').value || null,
        ExpiryDate: el.querySelector('.pi-exp').value || null,
    }));
    try {
        await api('/purchases/', { method: 'POST', body: {
            SupplierID: parseInt(document.getElementById('poSupplier').value),
            OrderDate: document.getElementById('poDate').value,
            ExpectedDelivery: document.getElementById('poDelivery').value || null,
            items,
        }});
        closeModal(); showToast('Purchase order created & received!'); loadPurchases();
    } catch(e) { showToast(e.message,'error'); }
}

async function viewPurchase(id) {
    const po = await api(`/purchases/${id}`);
    openModal(`Purchase Order #PO-${id}`, `
        <p><strong>Supplier:</strong> ${po.SupplierName || '-'}</p>
        <p><strong>Date:</strong> ${formatDate(po.OrderDate)}</p>
        <p><strong>Status:</strong> <span class="badge ${getBadgeClass(po.Status)}">${po.Status}</span></p>
        <p><strong>Total:</strong> ${formatINR(po.TotalAmount)}</p>
        <hr style="border-color:var(--border);margin:12px 0">
        <table class="data-table"><thead><tr><th>Variant</th><th>Qty</th><th>Price</th></tr></thead><tbody>
            ${po.items.map(i => `<tr><td>${i.VariantID}</td><td>${i.Quantity}</td><td>${formatINR(i.UnitPrice)}</td></tr>`).join('')}
        </tbody></table>`, '');
}
