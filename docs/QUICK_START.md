# TallyBI - Quick Start Guide

## 🚀 Single Command Setup

**एकाच command मध्ये FastAPI Backend + Frontend UI दोन्ही run होतील!**

---

## ⚡ Quick Start (3 Steps)

### 1️⃣ **Virtual Environment Activate करा**
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\TallyBI"
venv\Scripts\activate
```

### 2️⃣ **Application Run करा**
```bash
python -m app.main
```

### 3️⃣ **Browser मध्ये Open करा**
```
http://localhost:8000
```

**बस! इतकंच!** 🎉

---

## 🌐 Available URLs

एकाच server वर सगळं available आहे:

| URL | Description |
|-----|-------------|
| `http://localhost:8000/` | **Dashboard UI** (Main page) |
| `http://localhost:8000/ledgers.html` | Ledgers page |
| `http://localhost:8000/sync.html` | Sync management |
| `http://localhost:8000/vouchers.html` | Vouchers page |
| `http://localhost:8000/reports.html` | Reports page |
| `http://localhost:8000/docs` | **API Documentation** (Swagger) |
| `http://localhost:8000/redoc` | API Documentation (ReDoc) |
| `http://localhost:8000/api/v1/ledgers` | API Endpoint example |
| `http://localhost:8000/health` | Health check |

---

## 📋 Complete Setup (First Time)

### Prerequisites
- ✅ Python 3.11+ installed
- ✅ Tally Prime running
- ✅ Tally XML Server enabled (Port 9000)

### Installation Steps

```bash
# 1. Navigate to project
cd "D:\Project\Katara Dental\TDL\Pramit\TallyBI"

# 2. Create virtual environment (if not exists)
python -m venv venv

# 3. Activate virtual environment
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Copy environment file
copy .env.example .env

# 6. Edit configuration (optional)
notepad .env

# 7. Initialize database
python -m app.db.init_db

# 8. Run application
python -m app.main
```

---

## 🎯 What Happens When You Run?

```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Starting TallyBI v1.0.0
INFO:     Database initialized
INFO:     Frontend assets mounted at /assets
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

**Then open browser:** `http://localhost:8000`

---

## 🎨 What You'll See

### **Dashboard (http://localhost:8000/)**
- 📊 4 Stat Cards (Ledgers, Vouchers, Sync Status)
- 📈 2 Interactive Charts
- 📋 Recent Vouchers Table
- 📋 Recent Ledgers Table
- 🔄 Auto-refresh every 30 seconds

### **Navigation Sidebar**
- 🏠 Dashboard
- 🔄 Sync
- 📚 Ledgers
- 🧾 Vouchers
- 📊 Reports

---

## 🔧 Configuration

### Edit `.env` file:
```env
# Tally Settings
TALLY_SERVER=localhost
TALLY_PORT=9000
TALLY_COMPANY=Your Company Name

# Database
DATABASE_URL=sqlite:///./tally.db

# API
API_V1_PREFIX=/api/v1
```

---

## 🐛 Troubleshooting

### Issue: "Cannot connect to Tally"
**Solution:**
1. Ensure Tally is running
2. Press F11 in Tally
3. Go to Features > Enable Tally.NET Server
4. Check port is 9000

### Issue: "Port 8000 already in use"
**Solution:**
```bash
# Find process
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F

# Or use different port
uvicorn app.main:app --port 8001
```

### Issue: "Frontend not loading"
**Solution:**
```bash
# Check if frontend folder exists
dir frontend

# Should show:
# - index.html
# - ledgers.html
# - assets/
```

---

## 📱 Mobile Access

**Same network वर mobile/tablet वरून access करायचं?**

1. Find your computer's IP address:
```bash
ipconfig
# Look for IPv4 Address (e.g., 192.168.1.100)
```

2. Open on mobile browser:
```
http://192.168.1.100:8000
```

---

## 🔄 Daily Usage

### Start Application
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\TallyBI"
venv\Scripts\activate
python -m app.main
```

### Stop Application
Press `Ctrl+C` in terminal

---

## 🎯 Next Steps

### 1. **Sync Tally Data**
- Open: `http://localhost:8000/sync.html`
- Enter company name
- Click "Full Sync"
- Wait for completion

### 2. **View Data**
- Dashboard: `http://localhost:8000/`
- Ledgers: `http://localhost:8000/ledgers.html`
- Vouchers: `http://localhost:8000/vouchers.html`

### 3. **Generate Reports**
- Open: `http://localhost:8000/reports.html`
- Select report type
- Choose date range
- View/Export

---

## 📊 API Testing

### Using Swagger UI
1. Open: `http://localhost:8000/docs`
2. Click on any endpoint
3. Click "Try it out"
4. Fill parameters
5. Click "Execute"

### Using curl
```bash
# Get ledgers
curl http://localhost:8000/api/v1/ledgers?limit=10

# Get sync status
curl http://localhost:8000/api/v1/sync/status

# Check health
curl http://localhost:8000/health
```

---

## 🚀 Production Deployment

### Using Gunicorn (Recommended)
```bash
pip install gunicorn

gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Using Docker
```bash
docker-compose -f docker/docker-compose.yml up -d
```

---

## 📚 Documentation Links

- **API Documentation:** http://localhost:8000/docs
- **UI Documentation:** `UI_DOCUMENTATION.md`
- **Features Documentation:** `FEATURES_DOCUMENTATION.md`
- **Setup Guide:** `SETUP_GUIDE.md`
- **README:** `README.md`

---

## ✅ Checklist

Before starting:
- [ ] Python 3.11+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Database initialized
- [ ] Tally running with XML Server enabled
- [ ] `.env` file configured

---

## 🎉 Success!

**If you see the dashboard at `http://localhost:8000`, you're all set!**

**Enjoy using TallyBI!** 🚀

---

**Need Help?**
- Check logs in `logs/app.log`
- Review error messages in terminal
- Verify Tally connection
- Check database file `tally.db` exists
