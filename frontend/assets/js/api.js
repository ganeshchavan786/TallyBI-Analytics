/**
 * TallyBI API Client
 * Handles all communication with FastAPI backend
 */

class TallyBIAPI {
    constructor(baseURL = 'http://localhost:8000') {
        this.baseURL = baseURL;
    }
    
    /**
     * Generic request method
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });
            
            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || `API Error: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API Request Failed:', error);
            throw error;
        }
    }
    
    // ========== Sync Endpoints ==========
    
    async fullSync(data) {
        return this.request('/api/v1/sync/full', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    async incrementalSync(data) {
        return this.request('/api/v1/sync/incremental', {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    async getSyncStatus() {
        return this.request('/api/v1/sync/status');
    }
    
    async getSyncHistory(limit = 10) {
        return this.request(`/api/v1/sync/history?limit=${limit}`);
    }
    
    async checkTallyConnection() {
        return this.request('/api/v1/sync/tally-status');
    }
    
    // ========== Ledger Endpoints ==========
    
    async getLedgers(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/api/v1/ledgers?${query}`);
    }
    
    async getLedgerByGuid(guid) {
        return this.request(`/api/v1/ledgers/${guid}`);
    }
    
    async getLedgerBalance(guid, asOnDate = null) {
        const query = asOnDate ? `?as_on_date=${asOnDate}` : '';
        return this.request(`/api/v1/ledgers/${guid}/balance${query}`);
    }
    
    async searchLedgers(name, limit = 50) {
        return this.request(`/api/v1/ledgers/search/by-name?name=${encodeURIComponent(name)}&limit=${limit}`);
    }
    
    // ========== Voucher Endpoints ==========
    
    async getVouchers(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/api/v1/vouchers?${query}`);
    }
    
    async getVoucherByGuid(guid) {
        return this.request(`/api/v1/vouchers/${guid}`);
    }
    
    async getVoucherSummary(fromDate = null, toDate = null) {
        let query = '';
        if (fromDate) query += `from_date=${fromDate}`;
        if (toDate) query += `&to_date=${toDate}`;
        return this.request(`/api/v1/vouchers/summary/by-type?${query}`);
    }
    
    // ========== Group Endpoints ==========
    
    async getGroups(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/api/v1/groups?${query}`);
    }
    
    async getGroupByName(name) {
        return this.request(`/api/v1/groups/${encodeURIComponent(name)}`);
    }
    
    async getGroupLedgers(name) {
        return this.request(`/api/v1/groups/${encodeURIComponent(name)}/ledgers`);
    }
    
    // ========== Report Endpoints ==========
    
    async getTrialBalance(asOnDate = null) {
        const query = asOnDate ? `?as_on_date=${asOnDate}` : '';
        return this.request(`/api/v1/reports/trial-balance${query}`);
    }
    
    async getProfitLoss(fromDate = null, toDate = null) {
        let query = '';
        if (fromDate) query += `from_date=${fromDate}`;
        if (toDate) query += `&to_date=${toDate}`;
        return this.request(`/api/v1/reports/profit-loss?${query}`);
    }
    
    async getBalanceSheet(asOnDate = null) {
        const query = asOnDate ? `?as_on_date=${asOnDate}` : '';
        return this.request(`/api/v1/reports/balance-sheet${query}`);
    }
    
    async getDaybook(fromDate, toDate, ledger = null) {
        let query = `from_date=${fromDate}&to_date=${toDate}`;
        if (ledger) query += `&ledger=${encodeURIComponent(ledger)}`;
        return this.request(`/api/v1/reports/daybook?${query}`);
    }
}

// Create global API instance
const api = new TallyBIAPI();
