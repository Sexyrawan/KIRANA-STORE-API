// ===== SETTINGS PAGE (Category & Brand Tree) =====
async function renderSettings() {
    const content = document.getElementById('contentArea');
    content.innerHTML = `<div class="animate-in">
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px">
            <!-- Categories Tree -->
            <div class="glass-panel">
                <div class="panel-header">
                    <h3 class="panel-title">📂 Categories</h3>
                    <button class="btn btn-sm btn-primary" onclick="openAddCategory()"><i class="fas fa-plus"></i> Add</button>
                </div>
                <div id="categoryTree"><div class="skeleton" style="height:200px"></div></div>
            </div>
            <!-- Brands Tree -->
            <div class="glass-panel">
                <div class="panel-header">
                    <h3 class="panel-title">🏷️ Brands</h3>
                    <button class="btn btn-sm btn-primary" onclick="openAddBrand()"><i class="fas fa-plus"></i> Add</button>
                </div>
                <div id="brandTree"><div class="skeleton" style="height:200px"></div></div>
            </div>
        </div>
    </div>`;
    loadTrees();
}

async function loadTrees() {
    try {
        const [catTree, brandTree] = await Promise.all([api('/categories/tree'), api('/brands/tree')]);
        document.getElementById('categoryTree').innerHTML = renderTree(catTree, 'category');
        document.getElementById('brandTree').innerHTML = renderTree(brandTree, 'brand');
    } catch(e) { showToast('Error loading trees','error'); }
}

function renderTree(nodes, type, level = 0) {
    if (!nodes || nodes.length === 0) return '<p style="color:var(--text-muted);padding:8px">Empty</p>';
    return nodes.map(node => {
        const id = type === 'category' ? node.CategoryID : node.BrandID;
        const name = type === 'category' ? node.CategoryName : node.BrandName;
        const hasChildren = node.children && node.children.length > 0;
        return `<div class="tree-node" style="padding-left:${level * 20}px">
            <div class="tree-item" onclick="${hasChildren ? `toggleTreeChildren(this)` : ''}">
                <span class="tree-toggle">${hasChildren ? '▶' : '•'}</span>
                <span>${name}</span>
                <div class="tree-actions">
                    <button class="btn-icon btn-sm" onclick="event.stopPropagation();openAddChild${type === 'category' ? 'Category' : 'Brand'}(${id})" title="Add child">
                        <i class="fas fa-plus" style="font-size:0.7rem"></i>
                    </button>
                    <button class="btn-icon btn-sm" onclick="event.stopPropagation();delete${type === 'category' ? 'Category' : 'Brand'}(${id})" title="Delete">
                        <i class="fas fa-trash" style="font-size:0.7rem;color:var(--red)"></i>
                    </button>
                </div>
            </div>
            ${hasChildren ? `<div class="tree-children">${renderTree(node.children, type, level + 1)}</div>` : ''}
        </div>`;
    }).join('');
}

function toggleTreeChildren(el) {
    const children = el.nextElementSibling;
    if (children && children.classList.contains('tree-children')) {
        children.classList.toggle('open');
        const toggle = el.querySelector('.tree-toggle');
        toggle.textContent = children.classList.contains('open') ? '▼' : '▶';
    }
}

function openAddCategory(parentId = null) {
    openModal('Add Category', `
        <div class="form-group"><label class="form-label">Category Name</label><input type="text" id="catName"></div>
        ${parentId ? `<input type="hidden" id="catParent" value="${parentId}">` : `<div class="form-group"><label class="form-label">Parent (optional)</label><select id="catParent"><option value="">Root</option>${appData.categories.map(c => `<option value="${c.CategoryID}">${c.CategoryName}</option>`).join('')}</select></div>`}`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="saveCategory()">Save</button>`
    );
}

function openAddChildCategory(parentId) { openAddCategory(parentId); }

async function saveCategory() {
    try {
        const parentVal = document.getElementById('catParent').value;
        await api('/categories/', { method: 'POST', body: {
            CategoryName: document.getElementById('catName').value,
            ParentCategoryID: parentVal ? parseInt(parentVal) : null,
        }});
        closeModal(); showToast('Category added!'); loadTrees(); preloadData();
    } catch(e) { showToast(e.message,'error'); }
}

async function deleteCategory(id) {
    if (!confirm('Delete this category?')) return;
    try { await api(`/categories/${id}`, { method: 'DELETE' }); showToast('Deleted'); loadTrees(); preloadData(); }
    catch(e) { showToast(e.message,'error'); }
}

function openAddBrand(parentId = null) {
    openModal('Add Brand', `
        <div class="form-group"><label class="form-label">Brand Name</label><input type="text" id="brandName"></div>
        ${parentId ? `<input type="hidden" id="brandParent" value="${parentId}">` : `<div class="form-group"><label class="form-label">Parent (optional)</label><select id="brandParent"><option value="">Root</option>${appData.brands.map(b => `<option value="${b.BrandID}">${b.BrandName}</option>`).join('')}</select></div>`}`,
        `<button class="btn btn-secondary" onclick="closeModal()">Cancel</button><button class="btn btn-primary" onclick="saveBrand()">Save</button>`
    );
}

function openAddChildBrand(parentId) { openAddBrand(parentId); }

async function saveBrand() {
    try {
        const parentVal = document.getElementById('brandParent').value;
        await api('/brands/', { method: 'POST', body: {
            BrandName: document.getElementById('brandName').value,
            ParentBrandID: parentVal ? parseInt(parentVal) : null,
        }});
        closeModal(); showToast('Brand added!'); loadTrees(); preloadData();
    } catch(e) { showToast(e.message,'error'); }
}

async function deleteBrand(id) {
    if (!confirm('Delete this brand?')) return;
    try { await api(`/brands/${id}`, { method: 'DELETE' }); showToast('Deleted'); loadTrees(); preloadData(); }
    catch(e) { showToast(e.message,'error'); }
}
