// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// State management
let products = [];
let currentProduct = null;

// Initialize app on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeTabs();
    loadDashboard();
    loadProducts();
    setupEventListeners();
    
    // Check if offline mode is needed
    if (!navigator.onLine) {
        showOfflineNotification();
    }
});

// Tab Navigation
function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;
            
            // Remove active class from all
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to selected
            button.classList.add('active');
            document.getElementById(tabName).classList.add('active');
            
            // Load tab-specific data
            switch(tabName) {
                case 'dashboard':
                    loadDashboard();
                    break;
                case 'inventory':
                    loadProducts();
                    break;
                case 'sales':
                    loadSales();
                    loadTodaySummary();
                    break;
                case 'forecast':
                    loadForecasts();
                    loadReorderSuggestions();
                    break;
            }
        });
    });
}

// Setup Event Listeners
function setupEventListeners() {
    // Search and filters
    document.getElementById('search-products').addEventListener('input', filterProducts);
    document.getElementById('filter-category').addEventListener('change', filterProducts);
    document.getElementById('filter-status').addEventListener('change', filterProducts);
}

// Dashboard Functions
async function loadDashboard() {
    try {
        const response = await fetch(`${API_BASE_URL}/dashboard`);
        const data = await response.json();
        
        // Update stats
        document.getElementById('total-products').textContent = data.products.total;
        document.getElementById('low-stock').textContent = data.products.low_stock;
        document.getElementById('today-revenue').textContent = `₹${data.today.revenue.toFixed(2)}`;
        document.getElementById('today-profit').textContent = `₹${data.today.profit.toFixed(2)}`;
        
        // Load alerts
        loadAlerts(data.products.low_stock, data.products.out_of_stock);
        
        // Save to local storage for offline access
        localStorage.setItem('dashboardData', JSON.stringify(data));
    } catch (error) {
        console.error('Error loading dashboard:', error);
        loadOfflineDashboard();
    }
}

function loadAlerts(lowStock, outOfStock) {
    const alertsContainer = document.getElementById('alerts-container');
    alertsContainer.innerHTML = '';
    
    if (outOfStock > 0) {
        alertsContainer.innerHTML += `
            <div class="alert-item">
                🔴 ${outOfStock} product(s) are out of stock!
            </div>
        `;
    }
    
    if (lowStock > 0) {
        alertsContainer.innerHTML += `
            <div class="alert-item">
                🟡 ${lowStock} product(s) have low stock levels
            </div>
        `;
    }
    
    if (lowStock === 0 && outOfStock === 0) {
        alertsContainer.innerHTML = '<p>✅ All stock levels are healthy</p>';
    }
}

// Product/Inventory Functions
async function loadProducts() {
    try {
        const response = await fetch(`${API_BASE_URL}/products/`);
        products = await response.json();
        
        // Save to local storage
        localStorage.setItem('products', JSON.stringify(products));
        
        displayProducts(products);
        populateSaleProductSelect(products);
    } catch (error) {
        console.error('Error loading products:', error);
        loadOfflineProducts();
    }
}

function displayProducts(productList) {
    const tbody = document.getElementById('products-table-body');
    tbody.innerHTML = '';
    
    productList.forEach(product => {
        const statusClass = product.stock_status === 'normal' ? 'status-normal' : 
                           product.stock_status === 'low_stock' ? 'status-low' : 'status-out';
        
        const row = `
            <tr>
                <td>${product.name}</td>
                <td>${product.category || '-'}</td>
                <td>${product.current_stock} ${product.unit}</td>
                <td>₹${product.cost_price}</td>
                <td>₹${product.selling_price}</td>
                <td><span class="status-badge ${statusClass}">${product.stock_status.replace('_', ' ')}</span></td>
                <td>
                    <button class="btn btn-sm btn-success" onclick="showAddStockModal(${product.id}, '${product.name}', ${product.current_stock})">Add Stock</button>
                    <button class="btn btn-sm btn-danger" onclick="deleteProduct(${product.id})">Delete</button>
                </td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}

function filterProducts() {
    const searchTerm = document.getElementById('search-products').value.toLowerCase();
    const category = document.getElementById('filter-category').value;
    const status = document.getElementById('filter-status').value;
    
    let filtered = products.filter(product => {
        const matchesSearch = product.name.toLowerCase().includes(searchTerm);
        const matchesCategory = !category || product.category === category;
        const matchesStatus = !status || product.stock_status === status;
        
        return matchesSearch && matchesCategory && matchesStatus;
    });
    
    displayProducts(filtered);
}

// Sales Functions
async function loadSales() {
    try {
        const response = await fetch(`${API_BASE_URL}/sales/`);
        const sales = await response.json();
        
        displaySales(sales);
        
        // Save to local storage
        localStorage.setItem('sales', JSON.stringify(sales));
    } catch (error) {
        console.error('Error loading sales:', error);
        loadOfflineSales();
    }
}

async function loadTodaySummary() {
    try {
        const response = await fetch(`${API_BASE_URL}/sales/today`);
        const data = await response.json();
        
        document.getElementById('today-transactions').textContent = data.transaction_count;
        document.getElementById('today-sales-revenue').textContent = `₹${data.total_revenue.toFixed(2)}`;
        document.getElementById('today-sales-profit').textContent = `₹${data.total_profit.toFixed(2)}`;
    } catch (error) {
        console.error('Error loading today summary:', error);
    }
}

function displaySales(salesList) {
    const tbody = document.getElementById('sales-table-body');
    tbody.innerHTML = '';
    
    salesList.forEach(sale => {
        const date = new Date(sale.sale_date).toLocaleString();
        const row = `
            <tr>
                <td>${date}</td>
                <td>${sale.product_name}</td>
                <td>${sale.quantity}</td>
                <td>₹${sale.total_price}</td>
                <td>₹${sale.profit || 0}</td>
                <td>${sale.customer_name || '-'}</td>
                <td>${sale.payment_method}</td>
            </tr>
        `;
        tbody.innerHTML += row;
    });
}

// Forecast Functions
async function loadForecasts() {
    const days = document.getElementById('forecast-days').value;
    
    try {
        const response = await fetch(`${API_BASE_URL}/forecast/all?days=${days}`);
        const forecasts = await response.json();
        
        displayForecasts(forecasts);
    } catch (error) {
        console.error('Error loading forecasts:', error);
    }
}

function displayForecasts(forecasts) {
    const container = document.getElementById('forecast-container');
    container.innerHTML = '';
    
    forecasts.forEach(forecast => {
        const card = `
            <div class="forecast-card">
                <h4>${forecast.product_name}</h4>
                <div class="forecast-metric">
                    <span>Predicted Demand:</span>
                    <strong>${forecast.predicted_demand} units</strong>
                </div>
                <div class="forecast-metric">
                    <span>Confidence:</span>
                    <span class="confidence-${forecast.confidence}">${forecast.confidence}</span>
                </div>
                <div class="forecast-metric">
                    <small>${forecast.recommendation}</small>
                </div>
            </div>
        `;
        container.innerHTML += card;
    });
}

async function loadReorderSuggestions() {
    try {
        const response = await fetch(`${API_BASE_URL}/forecast/reorder-suggestions`);
        const suggestions = await response.json();
        
        displayReorderSuggestions(suggestions);
    } catch (error) {
        console.error('Error loading reorder suggestions:', error);
    }
}

function displayReorderSuggestions(suggestions) {
    const container = document.getElementById('reorder-container');
    container.innerHTML = '';
    
    if (suggestions.length === 0) {
        container.innerHTML = '<p>✅ No reorder needed at this time</p>';
        return;
    }
    
    suggestions.forEach(item => {
        const urgencyClass = `urgency-${item.urgency}`;
        const div = `
            <div class="reorder-item ${urgencyClass}">
                <div>
                    <strong>${item.product.name}</strong>
                    <br>Current Stock: ${item.product.current_stock}
                </div>
                <div>
                    Suggested Qty: <strong>${item.suggested_quantity}</strong>
                </div>
                <div>
                    Est. Cost: <strong>₹${item.estimated_cost.toFixed(2)}</strong>
                </div>
                <div>
                    Urgency: <strong>${item.urgency.toUpperCase()}</strong>
                </div>
            </div>
        `;
        container.innerHTML += div;
    });
}

// Modal Functions
function showAddProductModal() {
    document.getElementById('add-product-modal').style.display = 'block';
}

function showRecordSaleModal() {
    document.getElementById('record-sale-modal').style.display = 'block';
}

function showAddStockModal(productId, productName, currentStock) {
    document.getElementById('stock-product-id').value = productId;
    document.getElementById('stock-product-name').textContent = productName;
    document.getElementById('current-stock-display').textContent = currentStock;
    document.getElementById('add-stock-modal').style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

// Form Submissions
async function addProduct(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);
    
    try {
        const response = await fetch(`${API_BASE_URL}/products/`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            closeModal('add-product-modal');
            loadProducts();
            showNotification('Product added successfully!', 'success');
        }
    } catch (error) {
        console.error('Error adding product:', error);
        // Save to offline queue
        saveOfflineAction('addProduct', data);
        showNotification('Product saved offline. Will sync when online.', 'info');
    }
    
    event.target.reset();
}

async function recordSale(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);
    
    try {
        const response = await fetch(`${API_BASE_URL}/sales/`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            closeModal('record-sale-modal');
            loadSales();
            loadTodaySummary();
            loadProducts(); // Refresh stock levels
            showNotification('Sale recorded successfully!', 'success');
        }
    } catch (error) {
        console.error('Error recording sale:', error);
        // Save to offline queue
        saveOfflineAction('recordSale', data);
        showNotification('Sale saved offline. Will sync when online.', 'info');
    }
    
    event.target.reset();
}

async function addStock(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);
    const productId = data.product_id;
    
    try {
        const response = await fetch(`${API_BASE_URL}/products/${productId}/add-stock`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({quantity: parseInt(data.quantity), notes: data.notes})
        });
        
        if (response.ok) {
            closeModal('add-stock-modal');
            loadProducts();
            showNotification('Stock added successfully!', 'success');
        }
    } catch (error) {
        console.error('Error adding stock:', error);
        saveOfflineAction('addStock', data);
        showNotification('Stock update saved offline. Will sync when online.', 'info');
    }
    
    event.target.reset();
}

async function deleteProduct(productId) {
    if (!confirm('Are you sure you want to delete this product?')) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/products/${productId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            loadProducts();
            showNotification('Product deleted successfully!', 'success');
        }
    } catch (error) {
        console.error('Error deleting product:', error);
        showNotification('Error deleting product', 'error');
    }
}

// Helper Functions
function populateSaleProductSelect(productList) {
    const select = document.getElementById('sale-product-select');
    select.innerHTML = '<option value="">Select Product</option>';
    
    productList.forEach(product => {
        if (product.current_stock > 0) {
            select.innerHTML += `<option value="${product.id}" data-price="${product.selling_price}">${product.name} (Stock: ${product.current_stock})</option>`;
        }
    });
}

function updateSalePrice() {
    const select = document.getElementById('sale-product-select');
    const selectedOption = select.options[select.selectedIndex];
    const price = selectedOption.dataset.price || 0;
    document.getElementById('sale-unit-price').textContent = price;
    updateSaleTotal();
}

function updateSaleTotal() {
    const quantity = document.querySelector('input[name="quantity"]').value || 0;
    const unitPrice = parseFloat(document.getElementById('sale-unit-price').textContent) || 0;
    const total = quantity * unitPrice;
    document.getElementById('sale-total').textContent = total.toFixed(2);
}

// Offline Support Functions
function saveOfflineAction(action, data) {
    const offlineQueue = JSON.parse(localStorage.getItem('offlineQueue') || '[]');
    offlineQueue.push({
        action,
        data,
        timestamp: new Date().toISOString()
    });
    localStorage.setItem('offlineQueue', JSON.stringify(offlineQueue));
}

function loadOfflineDashboard() {
    const data = JSON.parse(localStorage.getItem('dashboardData') || '{}');
    if (data.products) {
        document.getElementById('total-products').textContent = data.products.total || '-';
        document.getElementById('low-stock').textContent = data.products.low_stock || '-';
        document.getElementById('today-revenue').textContent = `₹${(data.today?.revenue || 0).toFixed(2)}`;
        document.getElementById('today-profit').textContent = `₹${(data.today?.profit || 0).toFixed(2)}`;
    }
}

function loadOfflineProducts() {
    const savedProducts = JSON.parse(localStorage.getItem('products') || '[]');
    products = savedProducts;
    displayProducts(products);
    populateSaleProductSelect(products);
}

function loadOfflineSales() {
    const savedSales = JSON.parse(localStorage.getItem('sales') || '[]');
    displaySales(savedSales);
}

// Sync offline data when back online
window.addEventListener('online', async () => {
    showNotification('Back online! Syncing data...', 'info');
    await syncOfflineData();
});

window.addEventListener('offline', () => {
    showOfflineNotification();
});

async function syncOfflineData() {
    const offlineQueue = JSON.parse(localStorage.getItem('offlineQueue') || '[]');
    
    for (const item of offlineQueue) {
        try {
            switch(item.action) {
                case 'addProduct':
                    await fetch(`${API_BASE_URL}/products/`, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify(item.data)
                    });
                    break;
                case 'recordSale':
                    await fetch(`${API_BASE_URL}/sales/`, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify(item.data)
                    });
                    break;
                case 'addStock':
                    await fetch(`${API_BASE_URL}/products/${item.data.product_id}/add-stock`, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({quantity: parseInt(item.data.quantity), notes: item.data.notes})
                    });
                    break;
            }
        } catch (error) {
            console.error('Error syncing offline action:', error);
        }
    }
    
    // Clear offline queue after syncing
    localStorage.removeItem('offlineQueue');
    showNotification('Data synced successfully!', 'success');
    
    // Reload current data
    loadDashboard();
    loadProducts();
}

// Notifications
function showNotification(message, type = 'info') {
    // Simple notification - can be enhanced with a proper notification library
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem;
        background: ${type === 'success' ? '#51cf66' : type === 'error' ? '#ff6b6b' : '#667eea'};
        color: white;
        border-radius: 4px;
        z-index: 9999;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

function showOfflineNotification() {
    showNotification('You are offline. Data will be saved locally and synced when online.', 'info');
}
