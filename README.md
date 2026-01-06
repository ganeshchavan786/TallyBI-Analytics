# TallyBI - Tally Business Intelligence Dashboard

A modern web-based Business Intelligence dashboard for Tally ERP, providing real-time data visualization and analysis.

## 🚀 Features

- **Dashboard**: Real-time overview of business metrics
- **Sync Management**: Automated data synchronization with Tally
- **Ledgers**: Complete ledger management with search and filters
- **Groups**: Hierarchical group structure visualization
- **Vouchers**: Transaction view with detailed ledger entries (Dr/Cr)

## 📋 Prerequisites

- Python 3.8+
- Tally ERP 9 or TallyPrime
- Tally configured to accept HTTP requests (port 9000)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd TallyBI
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your Tally server details
   ```

## 🚀 Running the Application

1. **Start Tally ERP**
   - Open company
   - Enable ODBC/HTTP server (port 9000)

2. **Start TallyBI Server**
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

3. **Access Dashboard**
   ```
   http://localhost:8000
   ```

## 📊 Usage

### Initial Sync
1. Navigate to Sync page: `http://localhost:8000/sync.html`
2. Select date range
3. Click "Start Sync"
4. Wait for completion

### View Data
- **Ledgers**: `http://localhost:8000/ledgers.html`
- **Groups**: `http://localhost:8000/groups.html`
- **Vouchers**: `http://localhost:8000/vouchers.html`

### Voucher Details
- Click "View" button on any voucher
- Modal shows complete transaction with Dr/Cr entries
- Displays ledger-wise breakdown with totals

## 📁 Project Structure

```
TallyBI/
├── app/                    # Backend application
│   ├── api/               # API endpoints
│   ├── core/              # Core functionality (TDL, parsers)
│   ├── models/            # Pydantic models
│   ├── repositories/      # Data access layer
│   └── services/          # Business logic
├── frontend/              # Frontend HTML/CSS/JS
├── docs/                  # Documentation
├── logs/                  # Tally response logs
├── archive/               # Archived scripts and docs
│   ├── poc_scripts/      # POC test scripts
│   ├── debug_scripts/    # Debug utilities
│   ├── check_scripts/    # Data verification scripts
│   └── old_docs/         # Old documentation
├── requirements.txt       # Python dependencies
├── .env                   # Environment configuration
└── tally.db              # SQLite database

```

## 🔧 Configuration

### Environment Variables (.env)
```env
TALLY_HOST=localhost
TALLY_PORT=9000
DATABASE_URL=sqlite:///./tally.db
```

### Tally Configuration
1. Gateway of Tally → F12 (Configure)
2. Advanced Configuration
3. Enable ODBC Server: Yes
4. Port: 9000

## 📚 API Documentation

API documentation available at: `http://localhost:8000/docs`

### Key Endpoints
- `GET /api/v1/ledgers` - List all ledgers
- `GET /api/v1/groups` - List all groups
- `GET /api/v1/vouchers` - List all vouchers
- `GET /api/v1/vouchers/{guid}/details` - Voucher with entries
- `POST /api/v1/sync/full` - Full data sync

## 🗄️ Database

SQLite database with following main tables:
- `mst_ledger` - Ledger master data
- `mst_group` - Group master data
- `trn_voucher` - Voucher headers
- `trn_accounting` - Ledger entries (Dr/Cr)

## 🐛 Troubleshooting

### Tally Connection Issues
- Verify Tally is running
- Check ODBC server is enabled (port 9000)
- Ensure company is loaded

### Sync Failures
- Check Tally response logs in `logs/` folder
- Verify date format (d-MMM-yyyy)
- Check server logs for errors

### UI Issues
- Clear browser cache
- Check browser console for errors
- Verify API endpoints are accessible

## 📝 Development

### Running Tests
```bash
# Archived test scripts available in archive/ folder
python archive/check_scripts/check_voucher_tables.py
```

### Adding New Features
1. Update TDL generator (`app/core/tdl_generator.py`)
2. Update parser (`app/core/tally_parser.py`)
3. Update models (`app/models/`)
4. Update repository (`app/repositories/`)
5. Update API endpoints (`app/api/v1/endpoints/`)
6. Update frontend (`frontend/`)

## 📄 License

[Your License Here]

## 👥 Contributors

[Your Name/Team]

## 📞 Support

For issues and questions, please contact [support email/link]

---

**Note**: All POC scripts, debug utilities, and old documentation have been archived in the `archive/` folder for reference.
