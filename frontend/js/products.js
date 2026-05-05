// ===== PRODUCTS PAGE =====
async function renderProducts() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `<div class="animate-in">
        <div class="panel-header" style="margin-bottom:20px">
            <div style="display:flex;gap:12px;align-items:center">
                <input type="text" id="productSearch" placeholder="Search products..." style="width:300px" onkeyup="searchProducts(this.value)">
                <select id="filterCategory" onchange="filterProducts()" style="width:180px"><option value="">All Categories</option></select>
                <select id="filterBrand" onchange="filterProducts()" style="width:180px"><option value="">All Brands</option></select>
            </div>
            <button class="btn btn-primary" onclick="openAddProduct()"><i class="fas fa-plus"></i> Add Product</button>
        </div>
        <div class="glass-panel" style="padding:0;overflow:hidden">
            <table class="data-table" id="productsTable">
                <thead><tr><th>Product</th><th>Brand</th><th>Category</th><th>Variants</th><th>Actions</th></tr></thead>
                <tbody id="productsBody"><tr><td colspan="5"><div class="skeleton" style="height:200px"></div></td></tr></tbody>
            </table>
        </div>
    </div>`;
    populateFilters();
    loadProducts();
}

async function populateFilters() {
    if (appData.categories.length === 0) await preloadData();
    const catSel = document.getElementById('filterCategory');
    const brandSel = document.getElementById('filterBrand');
    appData.categories.forEach(c => { catSel.innerHTML += `<option value="${c.CategoryID}">${c.CategoryName}</option>`; });
    appData.brands.forEach(b => { brandSel.innerHTML += `<option value="${b.BrandID}">${b.BrandName}</option>`; });
}

async function loadProducts(search='', categoryId='', brandId='') {
    try {
        let url = '/products/?limit=100';
        if (search) url += `&search=${encodeURIComponent(search)}`;
        if (categoryId) url += `&category_id=${categoryId}`;
        if (brandId) url += `&brand_id=${brandId}`;
        const products = await api(url);
        const body = document.getElementById('productsBody');
        if (products.length === 0) { body.innerHTML = '<tr><td colspan="5" style="text-align:center;padding:40px;color:var(--text-muted)">No products found</td></tr>'; return; }
        body.innerHTML = products.map(p => `<tr>
            <td><strong>${p.ProductName}</strong></td>
            <td>${p.BrandName || '-'}</td><td>${p.CategoryName || '-'}</td>
            <td><button class="btn btn-sm btn-secondary" onclick="showVariants(${p.ProductID},'${p.ProductName}')"><i class="fas fa-cubes"></i> Variants</button></td>
            <td><button class="btn-icon" onclick="editProduct(${p.ProductID})"><i class="fas fa-edit"></i></button>
                <button class="btn-icon" onclick="deleteProduct(${p.ProductID})"><i class="fas fa-trash" style="color:var(--red)"></i></button></td>
        </tr>`).join('');
    } catch(e) { showToast('Error loading products','error'); }
}

const searchProducts = debounce(q => loadProducts(q, document.getElementById('filterCategory').value, document.getElementById('filterBrand').value));
function filterProducts() { loadProducts(document.getElementById('productSearch')?.value||'', document.getElementById('filterCategory').value, document.getElementById('filterBrand').value); }

function openAddProduct() {
    const catOpts = appData.categories.map(c => `<option value="${c.CategoryID}">${c.CategoryName}</option>`).join('');
    const brandOpts = appData.brands.map(b => `<option value="${b.BrandID}">${b.BrandName}</option>`).join('');
    openModal('Add Product', `
        <div class="form-group"><label class="form-label">Product Name</label><input type="text" id="fProductName"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Category</label><select id="fCategoryID">${catOpts}</select></div>
            <div class="form-group"><label class="form-label">Brand</label><select id="fBrandID">${brandOpts}</select></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Default Unit</label><input type="text" id="fDefaultUnit" value="kg"></div>
            <div class="form-group"><label class="form-label">Reorder Level</label><input type="number" id="fReorderLevel" value="10"></div>
        </div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="saveProduct()">Save Product</button>`
    );
}

async function saveProduct() {
    try {
        await api('/products/', { method: 'POST', body: {
            ProductName: document.getElementById('fProductName').value,
            CategoryID: parseInt(document.getElementById('fCategoryID').value),
            BrandID: parseInt(document.getElementById('fBrandID').value),
            DefaultUnit: document.getElementById('fDefaultUnit').value,
            ReorderLevel: parseInt(document.getElementById('fReorderLevel').value),
        }});
        closeModal(); showToast('Product added!'); loadProducts();
    } catch(e) { showToast(e.message,'error'); }
}

async function editProduct(id) {
    const p = await api(`/products/${id}`);
    const catOpts = appData.categories.map(c => `<option value="${c.CategoryID}" ${c.CategoryID===p.CategoryID?'selected':''}>${c.CategoryName}</option>`).join('');
    const brandOpts = appData.brands.map(b => `<option value="${b.BrandID}" ${b.BrandID===p.BrandID?'selected':''}>${b.BrandName}</option>`).join('');
    openModal('Edit Product', `
        <div class="form-group"><label class="form-label">Product Name</label><input type="text" id="fProductName" value="${p.ProductName}"></div>
        <div class="form-row">
            <div class="form-group"><label class="form-label">Category</label><select id="fCategoryID">${catOpts}</select></div>
            <div class="form-group"><label class="form-label">Brand</label><select id="fBrandID">${brandOpts}</select></div>
        </div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="updateProduct(${id})">Update</button>`
    );
}

async function updateProduct(id) {
    try {
        await api(`/products/${id}`, { method: 'PUT', body: {
            ProductName: document.getElementById('fProductName').value,
            CategoryID: parseInt(document.getElementById('fCategoryID').value),
            BrandID: parseInt(document.getElementById('fBrandID').value),
        }});
        closeModal(); showToast('Product updated!'); loadProducts();
    } catch(e) { showToast(e.message,'error'); }
}

async function deleteProduct(id) {
    if (!confirm('Delete this product?')) return;
    try { await api(`/products/${id}`, { method: 'DELETE' }); showToast('Product deleted'); loadProducts(); }
    catch(e) { showToast(e.message,'error'); }
}

async function showVariants(productId, productName) {
    const variants = await api(`/variants/?product_id=${productId}`);
    let html = `<div style="margin-bottom:16px"><button class="btn btn-sm btn-primary" onclick="openAddVariant(${productId})"><i class="fas fa-plus"></i> Add Variant</button></div>`;
    if (variants.length === 0) html += '<p style="color:var(--text-muted)">No variants yet</p>';
    else {
        html += `<table class="data-table"><thead><tr><th>SKU</th><th>Size</th><th>MRP</th><th>Price</th><th>Stock</th><th>Actions</th></tr></thead><tbody>
            ${variants.map(v => `<tr>
                <td><code>${v.SKU}</code></td><td>${v.Size} ${v.Unit}</td>
                <td>${formatINR(v.MRP)}</td><td>${formatINR(v.SellingPrice)}</td>
                <td><span class="badge ${v.StockQuantity < v.ReorderLevel ? 'badge-danger' : 'badge-success'}">${v.StockQuantity}</span></td>
                <td><button class="btn-icon" onclick="deleteVariant(${v.VariantID},${productId},'${productName}')"><i class="fas fa-trash" style="color:var(--red)"></i></button></td>
            </tr>`).join('')}</tbody></table>`;
    }
    openModal(`Variants — ${productName}`, html, '');
}

function openAddVariant(productId) {
    openModal('Add Variant', `
        <div class="form-row"><div class="form-group"><label class="form-label">Size</label><input type="number" id="fSize" step="0.01"></div>
        <div class="form-group"><label class="form-label">Unit</label><select id="fUnit"><option>kg</option><option>g</option><option>ltr</option><option>ml</option><option>pcs</option></select></div></div>
        <div class="form-row"><div class="form-group"><label class="form-label">MRP (₹)</label><input type="number" id="fMRP" step="0.01"></div>
        <div class="form-group"><label class="form-label">Selling Price (₹)</label><input type="number" id="fSellingPrice" step="0.01"></div></div>
        <div class="form-row"><div class="form-group"><label class="form-label">SKU</label><input type="text" id="fSKU"></div>
        <div class="form-group"><label class="form-label">Reorder Level</label><input type="number" id="fVReorderLevel" value="5"></div></div>`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="saveVariant(${productId})">Save</button>`
    );
}

async function saveVariant(productId) {
    try {
        await api('/variants/', { method: 'POST', body: {
            ProductID: productId, Size: parseFloat(document.getElementById('fSize').value),
            Unit: document.getElementById('fUnit').value, MRP: parseFloat(document.getElementById('fMRP').value),
            SellingPrice: parseFloat(document.getElementById('fSellingPrice').value),
            SKU: document.getElementById('fSKU').value, ReorderLevel: parseInt(document.getElementById('fVReorderLevel').value),
        }});
        closeModal(); showToast('Variant added!');
    } catch(e) { showToast(e.message,'error'); }
}

async function deleteVariant(id, pid, pname) {
    if (!confirm('Delete this variant?')) return;
    try { await api(`/variants/${id}`, { method: 'DELETE' }); showToast('Deleted'); showVariants(pid, pname); }
    catch(e) { showToast(e.message,'error'); }
}
