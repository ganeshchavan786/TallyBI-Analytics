# 🔄 Restart Server Instructions

## 🎯 **Problem:**
- Dashboard shows 404 error
- FastAPI server not running

## 🔧 **Solution: Restart Server**

### **1. Stop Current Server:**
- Press **Ctrl+C** in the terminal where server is running

### **2. Restart Server:**
```bash
# Activate virtual environment
venv\Scripts\activate

# Start server
python -m app.main
```

### **3. Wait for Server Ready:**
Should show:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

### **4. Test Dashboard:**
```
http://localhost:8000
```

### **5. Test Ledgers:**
```
http://localhost:8000/ledgers.html
```

---

## 📊 **Expected Results:**
- Dashboard: Shows 3810 ledgers, 262 vouchers
- Ledgers Page: Shows 3810 records with pagination
- All pages working properly

---

**Restart server to fix 404 error!** 🚀
