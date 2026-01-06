/**
 * Dashboard Page Logic
 */

let voucherChart = null;
let ledgerChart = null;

// Initialize dashboard
async function initDashboard() {
    try {
        await Promise.all([
            loadStats(),
            loadRecentVouchers(),
            loadRecentLedgers(),
            loadCharts()
        ]);
    } catch (error) {
        console.error('Dashboard initialization failed:', error);
    }
}

// Load statistics
async function loadStats() {
    try {
        // Get ledger count
        const ledgersData = await api.getLedgers({ limit: 1 });
        document.getElementById('totalLedgers').textContent = 
            formatNumber(ledgersData.total || 0);
        
        // Get voucher count
        const vouchersData = await api.getVouchers({ limit: 1 });
        document.getElementById('totalVouchers').textContent = 
            formatNumber(vouchersData.total || 0);
        
        // Get sync status
        const syncStatus = await api.getSyncStatus();
        updateSyncStatus(syncStatus);
        
    } catch (error) {
        console.error('Failed to load stats:', error);
        showError('Failed to load statistics');
    }
}

// Update sync status display
function updateSyncStatus(status) {
    const statusElement = document.getElementById('syncStatus');
    const lastSyncElement = document.getElementById('lastSync');
    
    if (status.is_running) {
        statusElement.innerHTML = '<span class="badge badge-warning">Syncing...</span>';
    } else {
        statusElement.innerHTML = '<span class="badge badge-success">Ready</span>';
    }
    
    if (status.last_sync_at) {
        lastSyncElement.textContent = formatDateTime(status.last_sync_at);
    }
}

// Load recent vouchers
async function loadRecentVouchers() {
    try {
        const data = await api.getVouchers({ limit: 10 });
        const tbody = document.querySelector('#recentVouchersTable tbody');
        
        if (!data.vouchers || data.vouchers.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" class="text-center">No vouchers found</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.vouchers.map(voucher => `
            <tr onclick="viewVoucher('${voucher.guid}')">
                <td>${formatDate(voucher.date)}</td>
                <td>${voucher.voucher_type}</td>
                <td>${voucher.voucher_number}</td>
                <td>${voucher.reference_number || '-'}</td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Failed to load vouchers:', error);
        const tbody = document.querySelector('#recentVouchersTable tbody');
        tbody.innerHTML = '<tr><td colspan="4" class="text-center">Failed to load data</td></tr>';
    }
}

// Load recent ledgers
async function loadRecentLedgers() {
    try {
        const data = await api.getLedgers({ limit: 10 });
        const tbody = document.querySelector('#recentLedgersTable tbody');
        
        if (!data.ledgers || data.ledgers.length === 0) {
            tbody.innerHTML = '<tr><td colspan="3" class="text-center">No ledgers found</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.ledgers.map(ledger => `
            <tr onclick="viewLedger('${ledger.guid}')">
                <td>${ledger.name}</td>
                <td>${ledger.parent || '-'}</td>
                <td class="text-right">${formatCurrency(ledger.opening_balance)}</td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Failed to load ledgers:', error);
        const tbody = document.querySelector('#recentLedgersTable tbody');
        tbody.innerHTML = '<tr><td colspan="3" class="text-center">Failed to load data</td></tr>';
    }
}

// Load charts
async function loadCharts() {
    try {
        await Promise.all([
            loadVoucherTypeChart(),
            loadTopLedgersChart()
        ]);
    } catch (error) {
        console.error('Failed to load charts:', error);
    }
}

// Load voucher type distribution chart
async function loadVoucherTypeChart() {
    try {
        // For now, use sample data
        // TODO: Implement actual API endpoint for voucher summary
        const sampleData = {
            labels: ['Sales', 'Purchase', 'Payment', 'Receipt', 'Journal'],
            data: [120, 80, 45, 60, 25]
        };
        
        const ctx = document.getElementById('voucherTypeChart').getContext('2d');
        
        if (voucherChart) {
            voucherChart.destroy();
        }
        
        voucherChart = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: sampleData.labels,
                datasets: [{
                    data: sampleData.data,
                    backgroundColor: [
                        '#3b82f6',
                        '#10b981',
                        '#f59e0b',
                        '#ef4444',
                        '#8b5cf6'
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Failed to load voucher chart:', error);
    }
}

// Load top ledgers chart
async function loadTopLedgersChart() {
    try {
        const data = await api.getLedgers({ limit: 10 });
        
        if (!data.ledgers || data.ledgers.length === 0) {
            return;
        }
        
        const labels = data.ledgers.map(l => l.name);
        const values = data.ledgers.map(l => Math.abs(parseFloat(l.opening_balance || 0)));
        
        const ctx = document.getElementById('topLedgersChart').getContext('2d');
        
        if (ledgerChart) {
            ledgerChart.destroy();
        }
        
        ledgerChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Opening Balance',
                    data: values,
                    backgroundColor: '#3b82f6'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                indexAxis: 'y',
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        beginAtZero: true
                    }
                }
            }
        });
        
    } catch (error) {
        console.error('Failed to load ledger chart:', error);
    }
}

// View voucher details
function viewVoucher(guid) {
    window.location.href = `vouchers.html?guid=${guid}`;
}

// View ledger details
function viewLedger(guid) {
    window.location.href = `ledgers.html?guid=${guid}`;
}

// Auto-refresh every 30 seconds
setInterval(async () => {
    try {
        const syncStatus = await api.getSyncStatus();
        updateSyncStatus(syncStatus);
    } catch (error) {
        console.error('Failed to refresh sync status:', error);
    }
}, 30000);

// Initialize on page load
document.addEventListener('DOMContentLoaded', initDashboard);
