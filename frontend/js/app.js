// ===== APP ROUTER & GLOBAL STATE =====
let currentPage = 'dashboard';
let appData = { categories: [], brands: [], suppliers: [], customers: [], products: [], variants: [] };

function navigateTo(page) {
    currentPage = page;
    document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
    const activeNav = document.querySelector(`.nav-item[data-page="${page}"]`);
    if (activeNav) activeNav.classList.add('active');
    document.getElementById('pageTitle').textContent = page.charAt(0).toUpperCase() + page.slice(1);
    const content = document.getElementById('contentArea');
    content.innerHTML = '<div class="skeleton" style="height:200px;margin-bottom:20px;"></div>';
    
    const renderers = {
        dashboard: renderDashboard, products: renderProducts, purchases: renderPurchases,
        sales: renderSales, customers: renderCustomers, suppliers: renderSuppliers,
        reports: renderReports, settings: renderSettings,
    };
    if (renderers[page]) renderers[page]();
}

function toggleSidebar() {
    document.getElementById('sidebar').classList.toggle('open');
}

const handleGlobalSearch = debounce(async (query) => {
    if (query.length < 2) return;
    navigateTo('products');
    setTimeout(() => {
        const searchInput = document.getElementById('productSearch');
        if (searchInput) { searchInput.value = query; searchProducts(query); }
    }, 500);
});

// Preload common data
async function preloadData() {
    try {
        const [cats, brands, suppliers, customers] = await Promise.all([
            api('/categories/'), api('/brands/'), api('/suppliers/'), api('/customers/'),
        ]);
        appData.categories = cats;
        appData.brands = brands;
        appData.suppliers = suppliers;
        appData.customers = customers;
    } catch (e) { console.warn('Preload failed:', e); }
}

// Init
window.addEventListener('DOMContentLoaded', () => {
    preloadData();
    navigateTo('dashboard');
    if (window.innerWidth <= 768) document.getElementById('menuToggle').style.display = 'block';
});
