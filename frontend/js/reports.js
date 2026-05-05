// ===== REPORTS PAGE =====
async function renderReports() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `<div class="animate-in">
        <div class="panel-header" style="margin-bottom:20px"><h3 class="panel-title">📊 Reports</h3></div>
        <!-- Report Tabs -->
        <div style="display:flex;gap:8px;margin-bottom:24px;flex-wrap:wrap">
            <button class="btn btn-primary" onclick="loadReport('stock')">Stock Summary</button>
            <button class="btn btn-secondary" onclick="loadReport('expiry')">Expiry Alerts</button>
            <button class="btn btn-secondary" onclick="loadReport('lowstock')">Low Stock</button>
            <button class="btn btn-secondary" onclick="loadReport('price')">Price History</button>
            <button class="btn btn-secondary" onclick="loadReport('customer')">Customer Ledger</button>
        </div>
        <div class="glass-panel" id="reportContent"><p style="color:var(--text-muted);text-align:center;padding:40px">Select a report above</p></div>
    </div>`;
    loadReport('stock');
}

async function loadReport(type) {
    const el = document.getElementById('reportContent');
    el.innerHTML = '<div class="skeleton" style="height:200px"></div>';
    try {
        if (type === 'stock') {
            const data = await api('/dashboard/stock-summary');
            let totalValue = 0;
            data.forEach(d => totalValue += d.StockValue);
            el.innerHTML = `<div class="panel-header"><h3 class="panel-title">Stock Summary</h3><span style="font-size:1.1rem;font-weight:600;color:var(--green)">Total Value: ${formatINR(totalValue)}</span></div>
                <table class="data-table"><thead><tr><th>Product</th><th>SKU</th><th>Size</th><th>MRP</th><th>Price</th><th>Stock</th><th>Value</th></tr></thead><tbody>
                ${data.map(d => `<tr><td>${d.ProductName}</td><td><code>${d.SKU}</code></td><td>${d.Size} ${d.Unit}</td><td>${formatINR(d.MRP)}</td><td>${formatINR(d.SellingPrice)}</td>
                    <td><span class="badge ${d.StockQuantity < 5 ? 'badge-danger' : 'badge-success'}">${d.StockQuantity}</span></td><td>${formatINR(d.StockValue)}</td></tr>`).join('')}
                </tbody></table>`;
        }
        else if (type === 'expiry') {
            const data = await api('/dashboard/expiry-alerts?days=90');
            el.innerHTML = `<div class="panel-header"><h3 class="panel-title">⏰ Expiry Alerts (Next 90 Days)</h3></div>
                <table class="data-table"><thead><tr><th>Product</th><th>Batch</th><th>Expiry</th><th>Days Left</th><th>Qty</th><th>Value</th></tr></thead><tbody>
                ${data.map(d => {
                    const urgency = d.DaysLeft <= 0 ? 'badge-danger' : d.DaysLeft <= 30 ? 'badge-warning' : 'badge-info';
                    return `<tr><td>${d.ProductName}</td><td><code>${d.BatchNo}</code></td><td>${d.ExpiryDate}</td>
                        <td><span class="badge ${urgency}">${d.DaysLeft <= 0 ? 'EXPIRED' : d.DaysLeft + ' days'}</span></td>
                        <td>${d.QuantityRemaining}</td><td>${formatINR(d.PurchasePrice * d.QuantityRemaining)}</td></tr>`;
                }).join('')}
                </tbody></table>`;
        }
        else if (type === 'lowstock') {
            const data = await api('/dashboard/low-stock');
            el.innerHTML = `<div class="panel-header"><h3 class="panel-title">🔴 Low Stock Items</h3></div>
                <table class="data-table"><thead><tr><th>Product</th><th>SKU</th><th>Current</th><th>Reorder At</th><th>Deficit</th></tr></thead><tbody>
                ${data.map(d => `<tr><td>${d.ProductName}</td><td><code>${d.SKU}</code></td>
                    <td><span class="badge badge-danger">${d.StockQuantity}</span></td>
                    <td>${d.ReorderLevel}</td><td style="color:var(--red);font-weight:600">-${d.Deficit}</td></tr>`).join('')}
                </tbody></table>`;
        }
        else if (type === 'price') {
            const data = await api('/dashboard/price-comparison');
            el.innerHTML = `<div class="panel-header"><h3 class="panel-title">💰 Purchase Price History</h3></div>
                <table class="data-table"><thead><tr><th>Product</th><th>SKU</th><th>Latest Price</th><th>Change</th><th>History</th></tr></thead><tbody>
                ${data.map(d => {
                    const latest = d.purchases[0];
                    const cls = d.priceChange > 0 ? 'price-up' : d.priceChange < 0 ? 'price-down' : 'price-same';
                    return `<tr><td>${d.ProductName}</td><td><code>${d.SKU}</code></td>
                        <td>${latest ? formatINR(latest.price) : '-'}</td>
                        <td class="${cls}" style="font-weight:600">${d.priceChange > 0 ? '▲' : d.priceChange < 0 ? '▼' : '—'} ${formatINR(Math.abs(d.priceChange))} (${d.changePercent}%)</td>
                        <td>${d.purchases.map(p => `${formatINR(p.price)} on ${p.date}`).join('<br>')}</td></tr>`;
                }).join('')}
                </tbody></table>`;
        }
        else if (type === 'customer') {
            const data = await api('/customers/outstanding');
            el.innerHTML = `<div class="panel-header"><h3 class="panel-title">👤 Customer Outstanding</h3></div>
                <table class="data-table"><thead><tr><th>Customer</th><th>Phone</th><th>Credit Limit</th><th>Outstanding</th><th>Status</th></tr></thead><tbody>
                ${data.map(d => {
                    const pct = d.CreditLimit > 0 ? (d.OutstandingAmount / d.CreditLimit * 100).toFixed(0) : 0;
                    const cls = pct > 80 ? 'badge-danger' : pct > 50 ? 'badge-warning' : 'badge-success';
                    return `<tr><td>${d.CustomerName}</td><td>${d.Phone}</td><td>${formatINR(d.CreditLimit)}</td>
                        <td>${formatINR(d.OutstandingAmount)}</td><td><span class="badge ${cls}">${pct}% used</span></td></tr>`;
                }).join('')}
                </tbody></table>`;
        }
    } catch(e) { el.innerHTML = `<p style="color:var(--red)">Error: ${e.message}</p>`; }
}
