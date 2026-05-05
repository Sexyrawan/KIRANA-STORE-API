// ===== CUSTOMERS PAGE =====
async function renderCustomers() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `<div class="animate-in">
        <div class="panel-header" style="margin-bottom:20px">
            <h3 class="panel-title">Customers</h3>
            <button class="btn btn-primary" onclick="openAddCustomer()"><i class="fas fa-plus"></i> Add Customer</button>
        </div>
        <div class="glass-panel" style="padding:0;overflow:hidden">
            <table class="data-table"><thead><tr><th>Name</th><th>Phone</th><th>Credit Limit</th><th>Outstanding</th><th>Actions</th></tr></thead>
                <tbody id="customersBody"><tr><td colspan="5"><div class="skeleton" style="height:150px"></div></td></tr></tbody>
            </table>
        </div>
    </div>`;
    loadCustomers();
}

async function loadCustomers() {
    try {
        const [customers, outstanding] = await Promise.all([api('/customers/'), api('/customers/outstanding')]);
        const outMap = {};
        outstanding.forEach(o => outMap[o.CustomerID] = o.OutstandingAmount);
        const body = document.getElementById('customersBody');
        body.innerHTML = customers.map(c => `<tr>
            <td><strong>${c.CustomerName}</strong></td><td>${c.Phone}</td>
            <td>${formatINR(c.CreditLimit)}</td>
            <td><span class="badge ${(outMap[c.CustomerID]||0) > 0 ? 'badge-warning' : 'badge-success'}">${formatINR(outMap[c.CustomerID]||0)}</span></td>
            <td>
                <button class="btn-icon" onclick="viewCustomerLedger(${c.CustomerID},'${c.CustomerName}')"><i class="fas fa-book"></i></button>
                <button class="btn-icon" onclick="editCustomer(${c.CustomerID})"><i class="fas fa-edit"></i></button>
                <button class="btn-icon" onclick="deleteCustomer(${c.CustomerID})"><i class="fas fa-trash" style="color:var(--red)"></i></button>
            </td>
        </tr>`).join('');
    } catch(e) { showToast('Error loading customers','error'); }
}

function openAddCustomer() {
    openModal('Add Customer', `
        <div class="form-group"><label class="form-label">Name</label><input type="text" id="cName"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Phone</label><input type="text" id="cPhone"></div>
            <div class="form-group"><label class="form-label">Credit Limit (₹)</label><input type="number" id="cCredit" value="0" step="100"></div>
        </div>
        <div class="form-group"><label class="form-label">Address</label><textarea id="cAddress" rows="2"></textarea></div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="saveCustomer()">Save</button>`
    );
}

async function saveCustomer() {
    try {
        await api('/customers/', { method: 'POST', body: {
            CustomerName: document.getElementById('cName').value,
            Phone: document.getElementById('cPhone').value,
            CreditLimit: parseFloat(document.getElementById('cCredit').value),
            Address: document.getElementById('cAddress').value,
        }});
        closeModal(); showToast('Customer added!'); loadCustomers(); preloadData();
    } catch(e) { showToast(e.message,'error'); }
}

async function editCustomer(id) {
    const c = await api(`/customers/${id}`);
    openModal('Edit Customer', `
        <div class="form-group"><label class="form-label">Name</label><input type="text" id="cName" value="${c.CustomerName}"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Phone</label><input type="text" id="cPhone" value="${c.Phone}"></div>
            <div class="form-group"><label class="form-label">Credit Limit (₹)</label><input type="number" id="cCredit" value="${c.CreditLimit}" step="100"></div>
        </div>
        <div class="form-group"><label class="form-label">Address</label><textarea id="cAddress" rows="2">${c.Address||''}</textarea></div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="updateCustomer(${id})">Update</button>`
    );
}

async function updateCustomer(id) {
    try {
        await api(`/customers/${id}`, { method: 'PUT', body: {
            CustomerName: document.getElementById('cName').value,
            Phone: document.getElementById('cPhone').value,
            CreditLimit: parseFloat(document.getElementById('cCredit').value),
            Address: document.getElementById('cAddress').value,
        }});
        closeModal(); showToast('Customer updated!'); loadCustomers();
    } catch(e) { showToast(e.message,'error'); }
}

async function deleteCustomer(id) {
    if (!confirm('Delete this customer?')) return;
    try { await api(`/customers/${id}`, { method: 'DELETE' }); showToast('Deleted'); loadCustomers(); }
    catch(e) { showToast(e.message,'error'); }
}

async function viewCustomerLedger(id, name) {
    const ledger = await api(`/customers/${id}/ledger`);
    let html = '<h4 style="margin-bottom:12px">Invoices</h4>';
    if (ledger.invoices.length === 0) html += '<p style="color:var(--text-muted)">No invoices</p>';
    else {
        html += `<table class="data-table"><thead><tr><th>Invoice</th><th>Date</th><th>Amount</th><th>Status</th></tr></thead><tbody>
            ${ledger.invoices.map(i => `<tr><td>#INV-${i.InvoiceID}</td><td>${formatDate(i.Date)}</td><td>${formatINR(i.NetAmount)}</td><td><span class="badge ${getBadgeClass(i.PaymentStatus)}">${i.PaymentStatus}</span></td></tr>`).join('')}
        </tbody></table>`;
    }
    html += '<h4 style="margin:16px 0 12px">Payments</h4>';
    if (ledger.payments.length === 0) html += '<p style="color:var(--text-muted)">No payments</p>';
    else {
        html += `<table class="data-table"><thead><tr><th>Invoice</th><th>Amount</th><th>Date</th><th>Mode</th></tr></thead><tbody>
            ${ledger.payments.map(p => `<tr><td>#INV-${p.InvoiceID}</td><td>${formatINR(p.Amount)}</td><td>${formatDate(p.Date)}</td><td>${p.Mode}</td></tr>`).join('')}
        </tbody></table>`;
    }
    openModal(`Ledger — ${name}`, html, '');
}
