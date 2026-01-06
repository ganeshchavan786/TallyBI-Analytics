# 🔍 Debugging Guide - Problem कसे शोधायचे

## 📋 Step-by-Step Debugging Process

### **Step 1: Server Restart करा**

```bash
# Terminal मध्ये
cd "D:\Project\Katara Dental\TDL\Pramit\TallyBI"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Watch for:**
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
2026-01-06 12:59:00,000 - tallybi - INFO - Starting TallyBI v1.0.0
```

---

### **Step 2: Sync Run करा**

```
http://localhost:8000/sync.html
Click "Start Sync" button
```

---

### **Step 3: Terminal Logs पहा**

Server terminal मध्ये हे दिसेल:

```
================================================================================
SYNCING LEDGERS - DETAILED DEBUG MODE
================================================================================
```

**Check करा:**

#### ✅ Step 1: TDL Format
```
TDL Format: XML (CORRECT)  ← हे असावे
```

**❌ Problem:** जर `CSV (OLD)` दिसला तर:
- **Issue:** `app/core/tdl_generator.py` line 40 मध्ये CSV आहे
- **Fix:** XML मध्ये बदला

---

#### ✅ Step 2: Response Count
```
<FLDNAME> tags in response: 3812  ← हे असावे
```

**❌ Problem:** जर 619 दिसला तर:
- **Issue:** Tally ने फक्त 619 च send केले (CSV format issue)
- **Fix:** TDL format XML करा

---

#### ✅ Step 3: Parser Count
```
Parsed ledgers count: 3812  ← हे असावे
Expected count: 3812
Parser count matches response tags!  ← हे दिसावे
```

**❌ Problem:** जर 619 parsed दिसला तर:
- **Issue:** Parser old code वापरतो (line-by-line)
- **Fix:** `app/core/tally_parser.py` मध्ये `re.findall()` use करा

---

#### ✅ Step 4-6: Database Insert
```
Inserted 500 ledgers...
Inserted 1000 ledgers...
...
Inserted 3500 ledgers...
Successfully synced 3812 ledgers
Verified: 3812 ledgers in database  ← Final count
```

**❌ Problem:** जर 619 च insert झाले तर:
- **Issue:** Loop मध्ये break होतो किंवा error येतो
- **Fix:** Error logs पहा

---

### **Step 4: Log Files Check करा**

#### File 1: Terminal Log
```powershell
# Latest 100 lines पहा
Get-Content logs\tallybi_20260106.log -Tail 100
```

**Search for problems:**
```powershell
# Errors शोधा
Select-String -Path logs\tallybi_20260106.log -Pattern "ERROR|Failed|MISMATCH"
```

#### File 2: Response File
```powershell
# Count tags
(Get-Content logs\tally_response_*.xml -Raw).Split('<FLDNAME>').Count - 1
```

**Expected:** 3812

---

### **Step 5: Database Verify करा**

```bash
python scripts\verify_ledger_structure.py
```

**Expected Output:**
```
Total Ledgers in Database: 3812
```

---

## 🐛 Common Problems & Solutions

### **Problem 1: 619 Ledgers Only**

**Symptoms:**
```
TDL Format: CSV (OLD - WILL TRUNCATE!)
<FLDNAME> tags: 619
Parsed count: 619
Database: 619
```

**Root Cause:** CSV format

**Solution:**
```python
# File: app/core/tdl_generator.py line 40
<SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>  # Change to XML
```

**Steps:**
1. Edit file
2. Delete `__pycache__` folders
3. Restart server
4. Run sync again

---

### **Problem 2: Parser Mismatch**

**Symptoms:**
```
TDL Format: XML (CORRECT)
<FLDNAME> tags: 3812
Parsed count: 619  ← Mismatch!
PARSER MISMATCH! Expected 3812, got 619
```

**Root Cause:** Old parser code (line-by-line)

**Solution:**
```python
# File: app/core/tally_parser.py line 32-40
# Should use re.findall() for entire response
for xml_tag, db_field in field_mapping.items():
    pattern = f'<{xml_tag}>(.*?)</{xml_tag}>'
    matches = re.findall(pattern, response, re.DOTALL)  # This!
    for i, match in enumerate(matches):
        if i >= len(results):
            results.append({})
        results[i][db_field] = TallyParser._convert_value(match.strip())
```

**Steps:**
1. Verify code has `re.findall()`
2. Delete `__pycache__` folders
3. Restart server
4. Run sync again

---

### **Problem 3: Insert Stops at 619**

**Symptoms:**
```
TDL Format: XML (CORRECT)
<FLDNAME> tags: 3812
Parsed count: 3812
Inserted 500 ledgers...
Inserted 619 ledgers...
[Stops here - no more progress]
```

**Root Cause:** Database error or loop break

**Solution:**
```powershell
# Check for errors in log
Select-String -Path logs\tallybi_20260106.log -Pattern "Failed to insert"
```

**Common causes:**
- Duplicate GUID
- NULL constraint violation
- Database lock

---

### **Problem 4: Cache Not Cleared**

**Symptoms:**
- Code changed but old behavior continues
- Parser still using old logic

**Solution:**
```powershell
# Delete all __pycache__ folders
Get-ChildItem -Path app -Recurse -Filter "__pycache__" -Directory | Remove-Item -Recurse -Force

# Restart server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

---

## 📊 Debugging Checklist

**Before Sync:**
- [ ] `__pycache__` deleted
- [ ] Server restarted
- [ ] `logs/` folder exists
- [ ] Database cleared (optional)
- [ ] Tally running with company loaded

**During Sync:**
- [ ] Watch terminal output
- [ ] Check "TDL Format: XML"
- [ ] Check response tag count
- [ ] Check parser count matches
- [ ] Watch insert progress

**After Sync:**
- [ ] Check terminal log file
- [ ] Count tags in response file
- [ ] Verify database count
- [ ] Check for errors in logs

---

## 🔍 Quick Debug Commands

```powershell
# 1. Check latest sync logs
Get-Content logs\tallybi_20260106.log -Tail 100

# 2. Find TDL format used
Select-String -Path logs\tallybi_20260106.log -Pattern "TDL Format"

# 3. Check counts
Select-String -Path logs\tallybi_20260106.log -Pattern "tags in response|Parsed ledgers count|Verified:"

# 4. Find errors
Select-String -Path logs\tallybi_20260106.log -Pattern "ERROR|Failed|MISMATCH"

# 5. Count response tags
(Get-Content logs\tally_response_*.xml -Raw).Split('<FLDNAME>').Count - 1

# 6. Verify database
python scripts\verify_ledger_structure.py
```

---

## 🎯 Success Indicators

**All these should match:**
```
TDL Format: XML (CORRECT)           ← Step 1
<FLDNAME> tags: 3812                ← Step 2 (Tally response)
Parsed count: 3812                  ← Step 3 (Parser)
Successfully synced 3812            ← Step 5 (Insert)
Verified: 3812 in database          ← Step 6 (Final)
Database verification: 3812         ← Script
```

**If any number is 619 → Problem at that step!**

---

## 📝 Example Debug Session

```
1. Run sync
2. Terminal shows: "TDL Format: CSV (OLD)"  ← Problem found!
3. Fix: Change to XML in tdl_generator.py
4. Delete __pycache__
5. Restart server
6. Run sync again
7. Terminal shows: "TDL Format: XML (CORRECT)"  ← Fixed!
8. All counts show 3812  ← Success!
```

---

**या guide ने तुम्हाला exact problem identify करायला मदत होईल!** 🔍
