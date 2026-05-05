// ===== SUPPLIERS PAGE =====
async function renderSuppliers() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `<div class="animate-in">
        <div class="panel-header" style="margin-bottom:20px">
            <h3 class="panel-title">Suppliers</h3>
            <button class="btn btn-primary" onclick="openAddSupplier()"><i class="fas fa-plus"></i> Add Supplier</button>
        </div>
        <div class="glass-panel" style="padding:0;overflow:hidden">
            <table class="data-table"><thead><tr><th>Name</th><th>GSTIN</th><th>Phone</th><th>Payment Terms</th><th>Actions</th></tr></thead>
                <tbody id="suppliersBody"><tr><td colspan="5"><div class="skeleton" style="height:150px"></div></td></tr></tbody>
            </table>
        </div>
    </div>`;
    loadSuppliers();
}

async function loadSuppliers() {
    try {
        const suppliers = await api('/suppliers/');
        const body = document.getElementById('suppliersBody');
        body.innerHTML = suppliers.map(s => `<tr>
            <td><strong>${s.SupplierName}</strong></td><td>${s.GSTIN||'-'}</td><td>${s.Phone}</td><td>${s.PaymentTerms}</td>
            <td>
                <button class="btn-icon" onclick="editSupplier(${s.SupplierID})"><i class="fas fa-edit"></i></button>
                <button class="btn-icon" onclick="deleteSupplier(${s.SupplierID})"><i class="fas fa-trash" style="color:var(--red)"></i></button>
            </td>
        </tr>`).join('');
    } catch(e) { showToast('Error loading suppliers','error'); }
}

function openAddSupplier() {
    openModal('Add Supplier', `
        <div class="form-group"><label class="form-label">Supplier Name</label><input type="text" id="sName"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Phone</label><input type="text" id="sPhone"></div>
            <div class="form-group"><label class="form-label">GSTIN</label><input type="text" id="sGSTIN"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Email</label><input type="email" id="sEmail"></div>
            <div class="form-group"><label class="form-label">Payment Terms</label><input type="text" id="sTerms" value="Net 30"></div>
        </div>
        <div class="form-group"><label class="form-label">Address</label><textarea id="sAddress" rows="2"></textarea></div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="saveSupplier()">Save</button>`
    );
}

async function saveSupplier() {
    try {
        await api('/suppliers/', { method: 'POST', body: {
            SupplierName: document.getElementById('sName').value,
            Phone: document.getElementById('sPhone').value,
            GSTIN: document.getElementById('sGSTIN').value || null,
            Email: document.getElementById('sEmail').value || null,
            PaymentTerms: document.getElementById('sTerms').value,
            Address: document.getElementById('sAddress').value || null,
        }});
        closeModal(); showToast('Supplier added!'); loadSuppliers(); preloadData();
    } catch(e) { showToast(e.message,'error'); }
}

async function editSupplier(id) {
    const s = await api(`/suppliers/${id}`);
    openModal('Edit Supplier', `
        <div class="form-group"><label class="form-label">Supplier Name</label><input type="text" id="sName" value="${s.SupplierName}"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Phone</label><input type="text" id="sPhone" value="${s.Phone}"></div>
            <div class="form-group"><label class="form-label">GSTIN</label><input type="text" id="sGSTIN" value="${s.GSTIN||''}"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Email</label><input type="email" id="sEmail" value="${s.Email||''}"></div>
            <div class="form-group"><label class="form-label">Payment Terms</label><input type="text" id="sTerms" value="${s.PaymentTerms||''}"></div>
        </div>
        <div class="form-group"><label class="form-label">Address</label><textarea id="sAddress" rows="2">${s.Address||''}</textarea></div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="updateSupplier(${id})">Update</button>`
    );
}

async function updateSupplier(id) {
    try {
        await api(`/suppliers/${id}`, { method: 'PUT', body: {
            SupplierName: document.getElementById('sName').value,
            Phone: document.getElementById('sPhone').value,
            GSTIN: document.getElementById('sGSTIN').value || null,
            Email: document.getElementById('sEmail').value || null,
            PaymentTerms: document.getElementById('sTerms').value,
            Address: document.getElementById('sAddress').value || null,
        }});
        closeModal(); showToast('Supplier updated!'); loadSuppliers();
    } catch(e) { showToast(e.message,'error'); }
}

async function deleteSupplier(id) {
    if (!confirm('Delete this supplier?')) return;
    try { await api(`/suppliers/${id}`, { method: 'DELETE' }); showToast('Deleted'); loadSuppliers(); }
    catch(e) { showToast(e.message,'error'); }
}
