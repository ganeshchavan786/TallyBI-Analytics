# TallyBI - Setup Guide

## 🚀 Quick Start (5 Minutes)

### Step 1: Prerequisites Check
```bash
# Verify Python version (3.11+)
python --version

# Verify Tally is running
# Open Tally Prime > F11 > Features > Enable Tally.NET Server (Port 9000)
```

### Step 2: Project Setup
```bash
# Navigate to project
cd "D:\Project\Katara Dental\TDL\Pramit\TallyBI"

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configuration
```bash
# Copy environment template
copy .env.example .env

# Edit .env file with your settings
notepad .env
```

**Required settings:**
```env
TALLY_SERVER=localhost
TALLY_PORT=9000
TALLY_COMPANY=Your Company Name
```

### Step 4: Initialize Database
```bash
# Copy database schema from Tally Kida project
copy "..\Tally Kida\database-structure.sql" database-structure.sql

# Initialize database
python -m app.db.init_db
```

### Step 5: Run Application
```bash
# Development mode
python -m app.main

# Or using uvicorn directly
uvicorn app.main:app --reload
```

### Step 6: Access API
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

---

## 📊 Testing the API

### 1. Check Tally Connection
```bash
curl http://localhost:8000/api/v1/sync/tally-status
```

### 2. Trigger Full Sync
```bash
curl -X POST http://localhost:8000/api/v1/sync/full \
  -H "Content-Type: application/json" \
  -d "{\"company\": \"Your Company Name\", \"from_date\": \"2025-04-01\", \"to_date\": \"2026-03-31\"}"
```

### 3. Get Ledgers
```bash
curl http://localhost:8000/api/v1/ledgers?limit=10
```

### 4. Get Vouchers
```bash
curl http://localhost:8000/api/v1/vouchers?limit=10
```

---

## 🐳 Docker Deployment

### Build and Run
```bash
# Build image
docker-compose -f docker/docker-compose.yml build

# Run container
docker-compose -f docker/docker-compose.yml up -d

# View logs
docker-compose -f docker/docker-compose.yml logs -f

# Stop
docker-compose -f docker/docker-compose.yml down
```

---

## 🔧 Development Workflow

### Project Structure
```
TallyBI/
├── app/
│   ├── api/          # API endpoints (Transport Layer)
│   ├── services/     # Business logic (Service Layer)
│   ├── repositories/ # Data access (Repository Layer)
│   ├── models/       # Pydantic models
│   ├── db/           # Database configuration
│   └── core/         # Core utilities
```

### Adding New Endpoint

**1. Create Pydantic Model** (`app/models/`)
```python
from pydantic import BaseModel

class MyModel(BaseModel):
    field1: str
    field2: int
```

**2. Create Repository** (`app/repositories/`)
```python
class MyRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_data(self):
        # Database queries here
        pass
```

**3. Create Service** (`app/services/`)
```python
class MyService:
    def __init__(self, my_repo: MyRepository):
        self.my_repo = my_repo
    
    async def process_data(self):
        # Business logic here
        pass
```

**4. Create Endpoint** (`app/api/v1/endpoints/`)
```python
@router.get("/my-endpoint")
async def my_endpoint(service: MyServiceDep):
    return await service.process_data()
```

---

## 🧪 Testing

### Run Tests
```bash
# Install dev dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# View coverage report
start htmlcov/index.html
```

---

## 🐛 Troubleshooting

### Issue: Cannot connect to Tally
**Solution:**
1. Ensure Tally is running
2. Check F11 > Features > Enable Tally.NET Server
3. Verify port 9000 is not blocked by firewall
4. Test: `curl http://localhost:9000`

### Issue: Database not found
**Solution:**
```bash
# Re-initialize database
python -m app.db.init_db
```

### Issue: Import errors
**Solution:**
```bash
# Ensure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: Port 8000 already in use
**Solution:**
```bash
# Find process using port
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F

# Or use different port
uvicorn app.main:app --port 8001
```

---

## 📚 Next Steps

1. **Implement Tally Sync Logic**
   - Complete `TallySyncService.full_sync()`
   - Complete `TallySyncService.incremental_sync()`
   - Implement XML parsing in `TallyClient`

2. **Add Report Logic**
   - Implement Trial Balance
   - Implement P&L Statement
   - Implement Balance Sheet

3. **Add Authentication**
   - JWT tokens
   - API key authentication
   - Role-based access control

4. **Add Caching**
   - Redis integration
   - Cache frequently accessed data

5. **Add Background Tasks**
   - Celery for scheduled syncs
   - Task queue management

---

## 🔐 Production Checklist

- [ ] Change `SECRET_KEY` in .env
- [ ] Set `DEBUG=False`
- [ ] Configure proper CORS origins
- [ ] Set up SSL/TLS
- [ ] Configure logging to file
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure backup strategy
- [ ] Set up CI/CD pipeline
- [ ] Load testing
- [ ] Security audit

---

## 📞 Support

For issues or questions:
- Check documentation: `README.md`
- Review code examples in `app/`
- Check logs in `logs/` folder

---

**Happy Coding! 🎉**
