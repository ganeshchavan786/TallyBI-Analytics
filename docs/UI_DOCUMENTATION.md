# TallyBI - Frontend UI Documentation

## 🎨 Overview

Modern, responsive web interface for TallyBI FastAPI backend with real-time data visualization and interactive dashboards.

---

## 📋 Table of Contents

1. [Architecture](#architecture)
2. [Technology Stack](#technology-stack)
3. [Features](#features)
4. [Pages & Components](#pages--components)
5. [API Integration](#api-integration)
6. [Design System](#design-system)
7. [Setup & Deployment](#setup--deployment)

---

## 🏗️ Architecture

### Frontend Structure
```
frontend/
├── index.html              # Main dashboard
├── sync.html              # Sync management
├── ledgers.html           # Ledger listing
├── vouchers.html          # Voucher listing
├── reports.html           # Financial reports
├── assets/
│   ├── css/
│   │   ├── main.css       # Global styles
│   │   ├── components.css # Component styles
│   │   └── responsive.css # Mobile responsive
│   ├── js/
│   │   ├── api.js         # API client
│   │   ├── app.js         # Main application
│   │   ├── charts.js      # Chart utilities
│   │   └── utils.js       # Helper functions
│   └── images/
│       └── logo.png
└── components/
    ├── navbar.html        # Navigation bar
    ├── sidebar.html       # Sidebar menu
    └── footer.html        # Footer
```

---

## 💻 Technology Stack

### Core Technologies
- **HTML5** - Semantic markup
- **CSS3** - Modern styling with Grid & Flexbox
- **Vanilla JavaScript (ES6+)** - No framework dependencies
- **Chart.js** - Data visualization
- **Font Awesome** - Icons
- **Google Fonts** - Typography

### Optional Enhancements
- **Alpine.js** - Lightweight reactivity (optional)
- **Tailwind CSS** - Utility-first CSS (optional)
- **HTMX** - Dynamic updates without JS (optional)

---

## ✨ Features

### 1. Dashboard (Home Page)
**Purpose:** Overview of Tally data with key metrics

**Components:**
- **Summary Cards**
  - Total Ledgers
  - Total Vouchers
  - Last Sync Time
  - Sync Status
  
- **Charts**
  - Voucher Type Distribution (Pie Chart)
  - Monthly Transaction Trend (Line Chart)
  - Top 10 Ledgers by Balance (Bar Chart)

- **Recent Activity**
  - Latest vouchers
  - Recent sync history

**API Endpoints Used:**
```javascript
GET /api/v1/ledgers?limit=10
GET /api/v1/vouchers?limit=10
GET /api/v1/sync/status
GET /api/v1/vouchers/summary/by-type
```

---

### 2. Sync Management Page
**Purpose:** Control Tally data synchronization

**Components:**
- **Sync Controls**
  - Full Sync Button
  - Incremental Sync Button
  - Sync Status Indicator
  - Progress Bar

- **Sync Configuration**
  - Company Name Input
  - Date Range Picker
  - Sync Type Selector

- **Sync History**
  - Table with past syncs
  - Status, Duration, Records synced

**API Endpoints Used:**
```javascript
POST /api/v1/sync/full
POST /api/v1/sync/incremental
GET /api/v1/sync/status
GET /api/v1/sync/history
GET /api/v1/sync/tally-status
```

---

### 3. Ledgers Page
**Purpose:** Browse and search ledger accounts

**Components:**
- **Search & Filter**
  - Search by name
  - Filter by parent group
  - Sort options

- **Ledger Table**
  - Columns: Name, Parent, Opening Balance, Actions
  - Pagination
  - Row click for details

- **Ledger Details Modal**
  - Full ledger information
  - Balance calculation
  - Transaction history

**API Endpoints Used:**
```javascript
GET /api/v1/ledgers?skip=0&limit=50
GET /api/v1/ledgers/{guid}
GET /api/v1/ledgers/{guid}/balance
GET /api/v1/ledgers/search/by-name?name=cash
```

---

### 4. Vouchers Page
**Purpose:** View and filter vouchers

**Components:**
- **Filter Panel**
  - Voucher Type dropdown
  - Date range picker
  - Ledger filter

- **Voucher Table**
  - Columns: Date, Type, Number, Reference, Amount
  - Pagination
  - Expandable rows

- **Voucher Details**
  - Accounting entries
  - Inventory details
  - Bill allocations

**API Endpoints Used:**
```javascript
GET /api/v1/vouchers?skip=0&limit=50
GET /api/v1/vouchers/{guid}
GET /api/v1/vouchers?voucher_type=Sales
GET /api/v1/vouchers?from_date=2025-01-01&to_date=2025-12-31
```

---

### 5. Reports Page
**Purpose:** Generate financial reports

**Components:**
- **Report Selector**
  - Trial Balance
  - Profit & Loss
  - Balance Sheet
  - Day Book

- **Report Parameters**
  - Date selection
  - Ledger filter (for Day Book)
  - Export options (PDF, Excel)

- **Report Display**
  - Formatted tables
  - Print-friendly layout
  - Export buttons

**API Endpoints Used:**
```javascript
GET /api/v1/reports/trial-balance?as_on_date=2025-12-31
GET /api/v1/reports/profit-loss?from_date=2025-04-01&to_date=2026-03-31
GET /api/v1/reports/balance-sheet?as_on_date=2025-12-31
GET /api/v1/reports/daybook?from_date=2025-01-01&to_date=2025-01-31
```

---

## 🔌 API Integration

### API Client (`assets/js/api.js`)

```javascript
class TallyBIAPI {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
    }
    
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.statusText}`);
        }
        
        return await response.json();
    }
    
    // Sync endpoints
    async fullSync(data) {
        return this.request('/api/v1/sync/full', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    async getSyncStatus() {
        return this.request('/api/v1/sync/status');
    }
    
    // Ledger endpoints
    async getLedgers(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/api/v1/ledgers?${query}`);
    }
    
    async getLedgerByGuid(guid) {
        return this.request(`/api/v1/ledgers/${guid}`);
    }
    
    // Voucher endpoints
    async getVouchers(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/api/v1/vouchers?${query}`);
    }
    
    // Report endpoints
    async getTrialBalance(asOnDate) {
        return this.request(`/api/v1/reports/trial-balance?as_on_date=${asOnDate}`);
    }
}

// Global API instance
const api = new TallyBIAPI();
```

### Error Handling

```javascript
async function fetchData(apiCall) {
    try {
        showLoader();
        const data = await apiCall();
        hideLoader();
        return data;
    } catch (error) {
        hideLoader();
        showError(error.message);
        console.error('API Error:', error);
    }
}
```

---

## 🎨 Design System

### Color Palette

```css
:root {
    /* Primary Colors */
    --primary: #2563eb;      /* Blue */
    --primary-dark: #1e40af;
    --primary-light: #60a5fa;
    
    /* Secondary Colors */
    --secondary: #10b981;    /* Green */
    --secondary-dark: #059669;
    
    /* Neutral Colors */
    --gray-50: #f9fafb;
    --gray-100: #f3f4f6;
    --gray-200: #e5e7eb;
    --gray-300: #d1d5db;
    --gray-600: #4b5563;
    --gray-800: #1f2937;
    --gray-900: #111827;
    
    /* Status Colors */
    --success: #10b981;
    --warning: #f59e0b;
    --error: #ef4444;
    --info: #3b82f6;
    
    /* Background */
    --bg-primary: #ffffff;
    --bg-secondary: #f9fafb;
    --bg-dark: #1f2937;
}
```

### Typography

```css
/* Font Families */
--font-primary: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
--font-mono: 'Fira Code', 'Courier New', monospace;

/* Font Sizes */
--text-xs: 0.75rem;    /* 12px */
--text-sm: 0.875rem;   /* 14px */
--text-base: 1rem;     /* 16px */
--text-lg: 1.125rem;   /* 18px */
--text-xl: 1.25rem;    /* 20px */
--text-2xl: 1.5rem;    /* 24px */
--text-3xl: 1.875rem;  /* 30px */
--text-4xl: 2.25rem;   /* 36px */
```

### Spacing

```css
--spacing-1: 0.25rem;  /* 4px */
--spacing-2: 0.5rem;   /* 8px */
--spacing-3: 0.75rem;  /* 12px */
--spacing-4: 1rem;     /* 16px */
--spacing-6: 1.5rem;   /* 24px */
--spacing-8: 2rem;     /* 32px */
--spacing-12: 3rem;    /* 48px */
```

### Components

#### Button Styles
```css
.btn {
    padding: 0.5rem 1rem;
    border-radius: 0.375rem;
    font-weight: 500;
    transition: all 0.2s;
}

.btn-primary {
    background: var(--primary);
    color: white;
}

.btn-primary:hover {
    background: var(--primary-dark);
}
```

#### Card Styles
```css
.card {
    background: white;
    border-radius: 0.5rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    padding: 1.5rem;
}
```

#### Table Styles
```css
.table {
    width: 100%;
    border-collapse: collapse;
}

.table th {
    background: var(--gray-50);
    padding: 0.75rem;
    text-align: left;
    font-weight: 600;
}

.table td {
    padding: 0.75rem;
    border-bottom: 1px solid var(--gray-200);
}
```

---

## 📱 Responsive Design

### Breakpoints

```css
/* Mobile First Approach */
/* Mobile: 0-640px (default) */
/* Tablet: 641px-1024px */
@media (min-width: 641px) { }

/* Desktop: 1025px+ */
@media (min-width: 1025px) { }
```

### Mobile Optimizations
- Collapsible sidebar
- Touch-friendly buttons (min 44px)
- Simplified tables (card view on mobile)
- Bottom navigation bar
- Swipe gestures

---

## 🚀 Setup & Deployment

### Development Setup

```bash
# No build step required - pure HTML/CSS/JS
# Just open index.html in browser

# Or use a simple HTTP server
python -m http.server 8080

# Or use Node.js http-server
npx http-server -p 8080
```

### Production Deployment

#### Option 1: Serve with FastAPI
```python
# Add to main.py
from fastapi.staticfiles import StaticFiles

app.mount("/ui", StaticFiles(directory="frontend", html=True), name="ui")
```

Access at: `http://localhost:8000/ui/index.html`

#### Option 2: Separate Web Server
- Deploy to Netlify/Vercel
- Use Nginx/Apache
- S3 + CloudFront

### Environment Configuration

```javascript
// assets/js/config.js
const config = {
    apiBaseURL: window.location.hostname === 'localhost' 
        ? 'http://localhost:8000'
        : 'https://api.yourdomain.com',
    
    refreshInterval: 30000, // 30 seconds
    pageSize: 50
};
```

---

## 🔐 Security Considerations

### CORS Configuration
```python
# In FastAPI main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080", "https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Authentication (Future)
- JWT token storage in localStorage
- Token refresh mechanism
- Protected routes
- Role-based UI elements

---

## 📊 Data Visualization

### Chart.js Integration

```javascript
// Pie Chart - Voucher Types
const ctx = document.getElementById('voucherTypeChart').getContext('2d');
new Chart(ctx, {
    type: 'pie',
    data: {
        labels: ['Sales', 'Purchase', 'Payment', 'Receipt'],
        datasets: [{
            data: [120, 80, 45, 60],
            backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444']
        }]
    }
});
```

### Real-time Updates

```javascript
// Auto-refresh data every 30 seconds
setInterval(async () => {
    const status = await api.getSyncStatus();
    updateStatusIndicator(status);
}, 30000);
```

---

## 🎯 User Experience Features

### Loading States
- Skeleton screens
- Spinner animations
- Progress bars

### Empty States
- Friendly messages
- Call-to-action buttons
- Helpful illustrations

### Error Handling
- Toast notifications
- Inline error messages
- Retry mechanisms

### Search & Filter
- Debounced search
- Multi-select filters
- Clear all filters button

---

## 📝 Code Examples

### Fetch and Display Ledgers

```javascript
async function loadLedgers() {
    const data = await fetchData(() => api.getLedgers({ limit: 50 }));
    
    const tbody = document.getElementById('ledgerTableBody');
    tbody.innerHTML = data.ledgers.map(ledger => `
        <tr onclick="viewLedger('${ledger.guid}')">
            <td>${ledger.name}</td>
            <td>${ledger.parent || '-'}</td>
            <td class="text-right">${formatCurrency(ledger.opening_balance)}</td>
        </tr>
    `).join('');
}
```

### Trigger Sync

```javascript
async function startFullSync() {
    const company = document.getElementById('companyInput').value;
    const fromDate = document.getElementById('fromDate').value;
    const toDate = document.getElementById('toDate').value;
    
    const result = await fetchData(() => api.fullSync({
        company,
        from_date: fromDate,
        to_date: toDate
    }));
    
    showSuccess('Sync started successfully!');
    pollSyncStatus();
}
```

---

## 🔄 State Management

### Simple State Object

```javascript
const appState = {
    currentPage: 'dashboard',
    filters: {},
    selectedItems: [],
    
    setState(key, value) {
        this[key] = value;
        this.notify();
    },
    
    notify() {
        // Trigger UI updates
        window.dispatchEvent(new CustomEvent('stateChange'));
    }
};
```

---

## 📦 Dependencies

### CDN Links

```html
<!-- Chart.js -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>

<!-- Font Awesome -->
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">

<!-- Google Fonts -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
```

---

## 🎨 UI Components Library

### Modal
```html
<div class="modal" id="myModal">
    <div class="modal-content">
        <span class="close">&times;</span>
        <h2>Modal Title</h2>
        <div class="modal-body">
            <!-- Content -->
        </div>
    </div>
</div>
```

### Toast Notification
```javascript
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => toast.remove(), 3000);
}
```

---

## 🚀 Performance Optimization

### Lazy Loading
```javascript
// Load data only when needed
const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            loadMoreData();
        }
    });
});
```

### Debouncing
```javascript
function debounce(func, wait) {
    let timeout;
    return function(...args) {
        clearTimeout(timeout);
        timeout = setTimeout(() => func.apply(this, args), wait);
    };
}

// Usage
const searchInput = document.getElementById('search');
searchInput.addEventListener('input', debounce(performSearch, 300));
```

---

## 📱 Progressive Web App (PWA)

### Manifest.json
```json
{
    "name": "TallyBI",
    "short_name": "TallyBI",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#ffffff",
    "theme_color": "#2563eb",
    "icons": [
        {
            "src": "/assets/images/icon-192.png",
            "sizes": "192x192",
            "type": "image/png"
        }
    ]
}
```

---

## 🎯 Future Enhancements

- [ ] Dark mode toggle
- [ ] Export to Excel/PDF
- [ ] Advanced filtering
- [ ] Saved report templates
- [ ] Email notifications
- [ ] Multi-language support
- [ ] Offline mode (Service Worker)
- [ ] Real-time sync status via WebSocket

---

**Built with modern web standards for maximum compatibility and performance** 🚀
