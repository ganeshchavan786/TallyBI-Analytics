# TallyBI - FastAPI Advanced Architecture

## 🚀 Overview

**TallyBI** is a production-ready FastAPI application that syncs Tally Prime data directly to SQLite and exposes REST APIs for business intelligence and reporting.

### Architecture Highlights (2026 Standards)
- ✅ **3-Layer Architecture:** API → Service → Repository
- ✅ **Dependency Injection:** FastAPI's native DI system
- ✅ **Async I/O:** High-performance async/await patterns
- ✅ **Pydantic V2:** Ultra-fast data validation
- ✅ **Docker Ready:** Production containerization
- ✅ **Type Safety:** Full type hints throughout

---

## 📁 Project Structure

```
TallyBI/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI application entry
│   ├── config.py                    # Configuration management
│   │
│   ├── api/                         # API Layer (Transport)
│   │   ├── __init__.py
│   │   ├── deps.py                  # Dependency injection
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── router.py            # Main router
│   │   │   ├── endpoints/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── sync.py          # Sync endpoints
│   │   │   │   ├── ledgers.py       # Ledger endpoints
│   │   │   │   ├── vouchers.py      # Voucher endpoints
│   │   │   │   ├── groups.py        # Group endpoints
│   │   │   │   └── reports.py       # Report endpoints
│   │
│   ├── services/                    # Service Layer (Business Logic)
│   │   ├── __init__.py
│   │   ├── tally_sync_service.py    # Tally sync orchestration
│   │   ├── ledger_service.py        # Ledger business logic
│   │   ├── voucher_service.py       # Voucher business logic
│   │   ├── report_service.py        # Report generation
│   │   └── tally_client.py          # Tally XML communication
│   │
│   ├── repositories/                # Data Access Layer
│   │   ├── __init__.py
│   │   ├── base.py                  # Base repository
│   │   ├── ledger_repository.py     # Ledger data access
│   │   ├── voucher_repository.py    # Voucher data access
│   │   ├── group_repository.py      # Group data access
│   │   └── config_repository.py     # Config data access
│   │
│   ├── models/                      # Pydantic Models
│   │   ├── __init__.py
│   │   ├── ledger.py                # Ledger schemas
│   │   ├── voucher.py               # Voucher schemas
│   │   ├── group.py                 # Group schemas
│   │   ├── sync.py                  # Sync request/response
│   │   └── common.py                # Common models
│   │
│   ├── db/                          # Database
│   │   ├── __init__.py
│   │   ├── session.py               # SQLite session management
│   │   ├── base.py                  # SQLAlchemy base
│   │   └── init_db.py               # Database initialization
│   │
│   ├── core/                        # Core utilities
│   │   ├── __init__.py
│   │   ├── xml_parser.py            # XML parsing utilities
│   │   ├── logging.py               # Logging configuration
│   │   ├── middleware.py            # Custom middleware
│   │   └── exceptions.py            # Custom exceptions
│   │
│   └── utils/                       # Helper utilities
│       ├── __init__.py
│       ├── date_utils.py            # Date formatting
│       └── string_utils.py          # String utilities
│
├── tests/                           # Test suite
│   ├── __init__.py
│   ├── conftest.py                  # Pytest fixtures
│   ├── test_api/
│   ├── test_services/
│   └── test_repositories/
│
├── alembic/                         # Database migrations
│   ├── versions/
│   └── env.py
│
├── scripts/                         # Utility scripts
│   ├── init_db.py                   # Initialize database
│   └── seed_data.py                 # Seed test data
│
├── docker/
│   ├── Dockerfile                   # Production Docker image
│   ├── Dockerfile.dev               # Development Docker image
│   └── docker-compose.yml           # Docker Compose setup
│
├── .env.example                     # Environment variables template
├── .gitignore
├── requirements.txt                 # Python dependencies
├── requirements-dev.txt             # Development dependencies
├── pyproject.toml                   # Project metadata
├── alembic.ini                      # Alembic configuration
├── tally_config.yaml                # Tally export configuration
└── README.md                        # This file
```

---

## 🏗️ Architecture Layers

### 1. API Layer (`app/api/`)
**Responsibility:** HTTP request/response handling, validation

- Receives HTTP requests
- Validates input using Pydantic models
- Calls service layer
- Returns formatted responses
- **No business logic here**

### 2. Service Layer (`app/services/`)
**Responsibility:** Business logic, orchestration

- Implements business rules
- Orchestrates multiple repositories
- Handles transactions
- Independent of HTTP layer
- Easily testable

### 3. Repository Layer (`app/repositories/`)
**Responsibility:** Data access, database operations

- CRUD operations
- Query building
- Database-specific logic
- Abstraction over SQLite

---

## 🔧 Technology Stack

### Core
- **FastAPI 0.109+** - Modern async web framework
- **Pydantic V2** - Data validation
- **SQLAlchemy 2.0+** - ORM with async support
- **SQLite** - Lightweight database
- **Python 3.11+** - Latest Python features

### Production
- **Uvicorn** - ASGI server
- **Gunicorn** - Process manager
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration

### Development
- **Pytest** - Testing framework
- **Black** - Code formatting
- **Ruff** - Fast linting
- **MyPy** - Type checking

---

## 🚀 Quick Start

### 1. Prerequisites
```bash
- Python 3.11+
- Tally Prime (XML Server enabled on port 9000)
- Docker (optional, for containerized deployment)
```

### 2. Installation

```bash
# Clone or navigate to project
cd "D:\Project\Katara Dental\TDL\Pramit\TallyBI"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env

# Initialize database
python scripts/init_db.py
```

### 3. Configuration

Edit `.env` file:
```env
# Application
APP_NAME=TallyBI
APP_VERSION=1.0.0
DEBUG=True

# Database
DATABASE_URL=sqlite:///./tally.db

# Tally Configuration
TALLY_SERVER=localhost
TALLY_PORT=9000
TALLY_COMPANY=Your Company Name

# API
API_V1_PREFIX=/api/v1
CORS_ORIGINS=["http://localhost:3000"]

# Logging
LOG_LEVEL=INFO
```

### 4. Run Development Server

```bash
# Using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using the run script
python -m app.main
```

Access:
- **API Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

---

## 🐳 Docker Deployment

### Development
```bash
docker-compose up --build
```

### Production
```bash
# Build image
docker build -f docker/Dockerfile -t tallybi:latest .

# Run container
docker run -d \
  -p 8000:8000 \
  -v $(pwd)/tally.db:/app/tally.db \
  -e TALLY_SERVER=host.docker.internal \
  tallybi:latest
```

---

## 📡 API Endpoints

### Sync Operations
- `POST /api/v1/sync/full` - Full data sync
- `POST /api/v1/sync/incremental` - Incremental sync
- `GET /api/v1/sync/status` - Sync status
- `GET /api/v1/sync/history` - Sync history

### Ledgers
- `GET /api/v1/ledgers` - List all ledgers
- `GET /api/v1/ledgers/{guid}` - Get ledger by GUID
- `GET /api/v1/ledgers/search` - Search ledgers
- `GET /api/v1/ledgers/{guid}/balance` - Get ledger balance

### Vouchers
- `GET /api/v1/vouchers` - List vouchers (with filters)
- `GET /api/v1/vouchers/{guid}` - Get voucher details
- `GET /api/v1/vouchers/search` - Search vouchers
- `GET /api/v1/vouchers/summary` - Voucher summary

### Groups
- `GET /api/v1/groups` - List all groups
- `GET /api/v1/groups/{name}` - Get group details
- `GET /api/v1/groups/{name}/ledgers` - Get ledgers in group

### Reports
- `GET /api/v1/reports/trial-balance` - Trial balance
- `GET /api/v1/reports/profit-loss` - P&L statement
- `GET /api/v1/reports/balance-sheet` - Balance sheet
- `GET /api/v1/reports/daybook` - Day book

---

## 🔐 Advanced Features

### 1. Dependency Injection
```python
from app.api.deps import get_db, get_ledger_service

@router.get("/ledgers")
async def get_ledgers(
    db: Session = Depends(get_db),
    service: LedgerService = Depends(get_ledger_service)
):
    return await service.get_all_ledgers()
```

### 2. Async Operations
```python
async def sync_tally_data():
    async with httpx.AsyncClient() as client:
        response = await client.post(tally_url, data=xml_request)
        return await parse_response(response)
```

### 3. Custom Middleware
- Request logging
- Performance monitoring
- Error handling
- CORS configuration

### 4. Background Tasks
```python
from fastapi import BackgroundTasks

@router.post("/sync/background")
async def sync_background(background_tasks: BackgroundTasks):
    background_tasks.add_task(sync_tally_data)
    return {"message": "Sync started in background"}
```

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_api/test_ledgers.py

# Run with verbose output
pytest -v
```

---

## 📊 Database Schema

### Master Tables
- `mst_group` - Account groups
- `mst_ledger` - Ledger accounts
- `mst_vouchertype` - Voucher types
- `mst_stock_item` - Stock items

### Transaction Tables
- `trn_voucher` - Voucher headers
- `trn_accounting` - Accounting entries
- `trn_inventory` - Inventory movements

### Configuration
- `config` - System configuration
- `sync_history` - Sync audit trail

---

## 🔄 Sync Workflow

### Full Sync
1. Connect to Tally XML Server
2. Fetch company information
3. Generate TDL XML requests
4. Parse XML responses
5. Bulk insert to SQLite
6. Update sync metadata

### Incremental Sync
1. Fetch last AlterID from database
2. Get current AlterID from Tally
3. Compare to detect changes
4. Fetch only changed records
5. Update/insert changed data
6. Update AlterID in config

---

## 📝 Development Guidelines

### Code Style
- Follow PEP 8
- Use type hints everywhere
- Document with docstrings
- Keep functions small and focused

### Naming Conventions
- Classes: `PascalCase`
- Functions/Variables: `snake_case`
- Constants: `UPPER_SNAKE_CASE`
- Private members: `_leading_underscore`

### Git Workflow
- Feature branches: `feature/feature-name`
- Bug fixes: `fix/bug-description`
- Commit messages: Conventional Commits format

---

## 🐛 Troubleshooting

### Tally Connection Issues
```bash
# Check Tally XML Server
curl http://localhost:9000

# Verify company is open in Tally
# Check F11 > Features > Enable Tally.NET Server
```

### Database Issues
```bash
# Reset database
rm tally.db
python scripts/init_db.py
```

### Port Already in Use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic V2 Docs](https://docs.pydantic.dev/latest/)
- [SQLAlchemy 2.0 Docs](https://docs.sqlalchemy.org/)
- [Tally Developer Documentation](https://tallysolutions.com/download/developer/)

---

## 📄 License

MIT License - See LICENSE file for details

---

## 👥 Contributors

- Project Lead: [Your Name]
- Based on: Tally Database Loader by Dhananjay Gokhale

---

## 🔮 Roadmap

- [ ] WebSocket support for real-time sync
- [ ] GraphQL API layer
- [ ] Redis caching
- [ ] Celery for background tasks
- [ ] Multi-company support
- [ ] Role-based access control
- [ ] API rate limiting
- [ ] Prometheus metrics
- [ ] Kubernetes deployment configs

---

**Built with ❤️ using FastAPI and modern Python practices**
