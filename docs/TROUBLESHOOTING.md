# TallyBI - Troubleshooting Guide

## ❌ **Common Issue: "No company is open in Tally"**

### **Symptoms:**
- Sync shows "Data synchronized successfully" but no data in database
- Error: "No company is open in Tally"
- Ledgers page shows 0 records

### **Root Cause:**
Tally is on **Gateway of Tally** screen. The `##SVCurrentCompany` variable doesn't work on Gateway screen.

### **Solution:**

**Option 1: Exit Gateway Screen (Recommended)**
```
1. In Tally, press Alt+G (Go To > Day Book)
2. Or open any voucher/ledger/report
3. Then run sync again
```

**Option 2: Specify Company Name**
```
1. In sync page, enter exact company name
2. Example: "Vrushali Infotech Pvt Ltd. 25-26"
3. Make sure name matches exactly (no line breaks)
```

---

## 🔍 **How to Verify:**

### **Test Script:**
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\TallyBI"
venv\Scripts\activate
python test_tally_simple.py
```

### **Expected Output (Working):**
```
Connection: OK
Company: Vrushali Infotech Pvt Ltd. 25-26  ✅
Ledgers: 150+
```

### **Problem Output:**
```
Connection: OK
Company: NOT DETECTED  ❌
Ledgers: 11 (XML format)
```

---

## 🎯 **Complete Working Setup:**

### **1. Tally Configuration:**
- ✅ Tally Prime running
- ✅ Company open
- ✅ **NOT on Gateway screen** (Important!)
- ✅ XML Server enabled (F11 > Features > Tally.NET Server)
- ✅ Port 9000

### **2. TallyBI Configuration:**
- ✅ Application running (`python -m app.main`)
- ✅ Browser at http://localhost:8000/sync.html
- ✅ Company name blank (for current company)
- ✅ Date range selected

### **3. Sync Process:**
```
1. Test Connection → Should show "Connected"
2. Leave company name blank
3. Select date range
4. Click "Start Sync"
5. Wait for completion
6. Check dashboard for data
```

---

## 🐛 **Other Common Issues:**

### **Issue: Port 9000 not accessible**
**Solution:**
```
1. Check Tally XML Server: F11 > Features
2. Verify port is 9000
3. Test: curl http://localhost:9000
```

### **Issue: Empty response from Tally**
**Solution:**
```
1. Exit Gateway screen (Alt+G)
2. Ensure company is loaded (not just selected)
3. Try opening a voucher first
```

### **Issue: Data synced but not showing**
**Solution:**
```
1. Check database:
   sqlite3 tally.db "SELECT COUNT(*) FROM mst_ledger;"
   
2. If count > 0, refresh browser
3. If count = 0, sync failed - check logs
```

---

## 📊 **Debug Commands:**

### **Check Database:**
```bash
sqlite3 tally.db
SELECT COUNT(*) FROM mst_ledger;
SELECT COUNT(*) FROM mst_group;
SELECT COUNT(*) FROM trn_voucher;
.quit
```

### **Check Logs:**
```bash
type logs\app.log | findstr "ERROR"
type logs\app.log | findstr "Syncing"
```

### **Test Tally Connection:**
```bash
python test_tally_simple.py
```

---

## ✅ **Success Checklist:**

Before sync:
- [ ] Tally running
- [ ] Company open
- [ ] **NOT on Gateway screen**
- [ ] XML Server enabled
- [ ] TallyBI running

After sync:
- [ ] "Data synchronized successfully" message
- [ ] Database has records (check with sqlite3)
- [ ] Dashboard shows counts
- [ ] Ledgers page shows data

---

## 🎯 **Quick Fix Summary:**

**If sync fails:**
1. **Press Alt+G in Tally** (most common fix!)
2. Run sync again
3. Check dashboard

**That's it!** 90% of issues are solved by exiting Gateway screen.

---

## 📞 **Still Not Working?**

Run debug script and share output:
```bash
python test_tally_simple.py
```

Check these:
1. Company name in test output
2. Ledger count
3. Any error messages

---

**Last Updated:** 05-Jan-2026, 4:09 PM
