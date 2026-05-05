// ===== DASHBOARD PAGE =====
async function renderDashboard() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `
        <div class="animate-in">
            <!-- Stats Cards -->
            <div class="stats-grid" id="statsGrid">
                <div class="stat-card red"><div class="stat-icon red"><i class="fas fa-rupee-sign"></i></div><div class="stat-value" id="statSales">--</div><div class="stat-label">Today's Sales</div></div>
                <div class="stat-card blue"><div class="stat-icon blue"><i class="fas fa-file-invoice"></i></div><div class="stat-value" id="statInvoices">--</div><div class="stat-label">Today's Invoices</div></div>
                <div class="stat-card gold"><div class="stat-icon gold"><i class="fas fa-exclamation-triangle"></i></div><div class="stat-value" id="statLowStock">--</div><div class="stat-label">Low Stock Items</div></div>
                <div class="stat-card green"><div class="stat-icon green"><i class="fas fa-warehouse"></i></div><div class="stat-value" id="statStockVal">--</div><div class="stat-label">Stock Value</div></div>
                <div class="stat-card purple"><div class="stat-icon purple"><i class="fas fa-credit-card"></i></div><div class="stat-value" id="statCredit">--</div><div class="stat-label">Pending Credit</div></div>
                <div class="stat-card red"><div class="stat-icon red"><i class="fas fa-clock"></i></div><div class="stat-value" id="statExpiry">--</div><div class="stat-label">Expiring Soon</div></div>
            </div>

            <!-- Quick Actions -->
            <div class="glass-panel">
                <div class="panel-header"><h3 class="panel-title">⚡ Quick Actions</h3></div>
                <div class="quick-actions">
                    <div class="quick-action-btn" onclick="navigateTo('products');setTimeout(()=>openAddProduct(),300)">
                        <span class="quick-action-icon">📦</span> Add Product
                    </div>
                    <div class="quick-action-btn" onclick="navigateTo('settings')">
                        <span class="quick-action-icon">📂</span> Add Category
                    </div>
                    <div class="quick-action-btn" onclick="navigateTo('settings')">
                        <span class="quick-action-icon">🏷️</span> Add Brand
                    </div>
                    <div class="quick-action-btn" onclick="navigateTo('purchases')">
                        <span class="quick-action-icon">🚚</span> New Purchase
                    </div>
                    <div class="quick-action-btn" onclick="navigateTo('sales')">
                        <span class="quick-action-icon">🧾</span> New Sale
                    </div>
                    <div class="quick-action-btn" onclick="navigateTo('customers')">
                        <span class="quick-action-icon">👤</span> Add Customer
                    </div>
                </div>
            </div>

            <!-- Two Column Layout -->
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;">
                <!-- Low Stock Alerts -->
                <div class="glass-panel">
                    <div class="panel-header">
                        <h3 class="panel-title">🔴 Low Stock Alerts</h3>
                        <button class="btn btn-sm btn-secondary" onclick="navigateTo('reports')">View All</button>
                    </div>
                    <div id="lowStockList"><div class="skeleton" style="height:120px"></div></div>
                </div>
                <!-- Sasta Saman - Price Comparison -->
                <div class="glass-panel">
                    <div class="panel-header">
                        <h3 class="panel-title">💰 Sasta Saman — Price Watch</h3>
                        <button class="btn btn-sm btn-secondary" onclick="navigateTo('reports')">Details</button>
                    </div>
                    <div id="priceCompareList"><div class="skeleton" style="height:120px"></div></div>
                </div>
            </div>

            <!-- Top Products -->
            <div class="glass-panel" style="margin-top:24px">
                <div class="panel-header"><h3 class="panel-title">🏆 Top Selling Products</h3></div>
                <div id="topProductsList"><div class="skeleton" style="height:120px"></div></div>
            </div>
        </div>
    `;
    loadDashboardData();
}

async function loadDashboardData() {
    try {
        const [stats, lowStock, topProducts, priceData] = await Promise.all([
            api('/dashboard/stats'), api('/dashboard/low-stock'),
            api('/dashboard/top-products'), api('/dashboard/price-comparison'),
        ]);

        document.getElementById('statSales').textContent = formatINR(stats.todaySales);
        document.getElementById('statInvoices').textContent = stats.todayInvoices;
        document.getElementById('statLowStock').textContent = stats.lowStockCount;
        document.getElementById('statStockVal').textContent = formatINR(stats.stockValue);
        document.getElementById('statCredit').textContent = formatINR(stats.pendingCredit);
        document.getElementById('statExpiry').textContent = stats.expiringSoon;

        // Low stock
        const lsEl = document.getElementById('lowStockList');
        if (lowStock.length === 0) { lsEl.innerHTML = '<p style="color:var(--green)">✅ All items well-stocked!</p>'; }
        else {
            lsEl.innerHTML = `<table class="data-table"><thead><tr><th>Product</th><th>SKU</th><th>Stock</th><th>Needed</th></tr></thead><tbody>
                ${lowStock.slice(0, 5).map(v => `<tr><td>${v.ProductName}</td><td><code>${v.SKU}</code></td><td><span class="badge badge-danger">${v.StockQuantity}</span></td><td>${v.ReorderLevel}</td></tr>`).join('')}
            </tbody></table>`;
        }

        // Top products
        const tpEl = document.getElementById('topProductsList');
        if (topProducts.length === 0) { tpEl.innerHTML = '<p style="color:var(--text-muted)">No sales data yet</p>'; }
        else {
            tpEl.innerHTML = `<table class="data-table"><thead><tr><th>Product</th><th>Qty Sold</th><th>Revenue</th></tr></thead><tbody>
                ${topProducts.map(p => `<tr><td>${p.name}</td><td>${p.quantity}</td><td>${formatINR(p.revenue)}</td></tr>`).join('')}
            </tbody></table>`;
        }

        // Price comparison
        const pcEl = document.getElementById('priceCompareList');
        const changed = priceData.filter(p => p.priceChange !== 0);
        if (changed.length === 0) { pcEl.innerHTML = '<p style="color:var(--text-muted)">No price changes detected</p>'; }
        else {
            pcEl.innerHTML = changed.slice(0, 5).map(p => {
                const cls = p.priceChange > 0 ? 'price-up' : 'price-down';
                const icon = p.priceChange > 0 ? '📈' : '📉';
                const arrow = p.priceChange > 0 ? '▲' : '▼';
                return `<div style="display:flex;justify-content:space-between;align-items:center;padding:8px 0;border-bottom:1px solid var(--border)">
                    <div><strong>${p.ProductName}</strong><br><small style="color:var(--text-muted)">${p.SKU}</small></div>
                    <div class="${cls}" style="text-align:right;font-weight:600">${icon} ${arrow} ${formatINR(Math.abs(p.priceChange))} <small>(${p.changePercent}%)</small></div>
                </div>`;
            }).join('');
        }
    } catch (e) { showToast('Failed to load dashboard data', 'error'); }
}
