# 🔍 TallyBI Debugging Guide

## 📊 Added Debugging Features

### **1. Detailed Logging in Sync Process**

**File:** `app/services/tally_sync_service.py`

**What's Logged:**

#### Step 1: TDL Generation
```
- XML length
- Format check (XML vs CSV)
- TDL saved to: logs/tdl_request_TIMESTAMP.xml
```

#### Step 2: Tally Response
```
- Response length (chars)
- Response size (KB)
- Response saved to: logs/tally_response_TIMESTAMP.xml
- Count of <FLDNAME> tags (expected ledger count)
```

#### Step 3: Parser
```
- Parser method used
- Parsed ledger count
- Expected count vs actual count
- MISMATCH warning if counts don't match
- First and last ledger samples
```

#### Step 4: Database Insert
```
- Records deleted
- Progress every 500 records
- Total inserted
- Final verification count
```

---

## 🚀 How to Debug Sync Issues

### **Method 1: Check Server Logs**

Server terminal मध्ये sync run केल्यावर हे दिसेल:

```
================================================================================
SYNCING LEDGERS - DETAILED DEBUG MODE
================================================================================
Step 1: Generating TDL XML...
Generated XML length: 5495 chars
TDL Format: XML (CORRECT)  ← Check this!
TDL saved to: logs/tdl_request_20260106_124500.xml

Step 2: Fetching from Tally...
Received response length: 829232 chars
Response size: 809.80 KB
Response saved to: logs/tally_response_20260106_124500.xml
<FLDNAME> tags in response: 3812  ← Expected count

Step 3: Parsing response...
Parser method: TallyParser.parse_ledgers()
Parsed ledgers count: 3812  ← Actual parsed
Expected count: 3812
Parser count matches response tags!  ← Success!
First ledger sample: {'guid': '...', 'name': '001-Ganesh Chavan', ...}
Last ledger sample: {'guid': '...', 'name': 'Zuber', ...}

Step 4: Clearing existing data...
Deleted 0 existing records

Step 5: Inserting new data...
Inserted 500 ledgers...
Inserted 1000 ledgers...
...
Inserted 3500 ledgers...

Step 6: Committing to database...
Successfully synced 3812 ledgers
Verified: 3812 ledgers in database
```

---

### **Method 2: Check Saved Files**

**Location:** `logs/` folder

**Files Created:**
```
logs/tdl_request_20260106_124500.xml    - TDL sent to Tally
logs/tally_response_20260106_124500.xml - Response from Tally
```

**Verify:**
1. Open `tdl_request_*.xml`
   - Check: `<SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>`
   - Should be XML, not CSV

2. Open `tally_response_*.xml`
   - Search for `<FLDNAME>`
   - Count should be 3,812

---

### **Method 3: Manual Verification**

```bash
# Check database count
python scripts\verify_ledger_structure.py

# Expected output:
Total Ledgers in Database: 3812
```

---

## 🐛 Common Issues & Solutions

### **Issue 1: Parser Mismatch**
```
Expected 3812, got 619
PARSER MISMATCH!
```

**Cause:** Old parser code (line-by-line) still cached

**Solution:**
```bash
# Delete cache
Get-ChildItem -Path app -Recurse -Filter "__pycache__" -Directory | Remove-Item -Recurse -Force

# Restart server
python -m uvicorn app.main:app --reload
```

---

### **Issue 2: CSV Format Detected**
```
TDL Format: CSV (OLD - WILL TRUNCATE!)
```

**Cause:** `tdl_generator.py` still has CSV format

**Solution:**
```python
# Check line 40 in app/core/tdl_generator.py
<SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>  # Should be XML
```

---

### **Issue 3: Response Count Mismatch**
```
<FLDNAME> tags in response: 3812
Parsed ledgers count: 619
```

**Cause:** Parser using old logic

**Solution:**
```python
# Check app/core/tally_parser.py line 32-40
# Should use re.findall(), not line-by-line
for xml_tag, db_field in field_mapping.items():
    pattern = f'<{xml_tag}>(.*?)</{xml_tag}>'
    matches = re.findall(pattern, response, re.DOTALL)  # This line!
```

---

## 📋 Debugging Checklist

Before running sync, verify:

- [ ] `__pycache__` folders deleted
- [ ] Server restarted fresh
- [ ] `logs/` folder exists
- [ ] Database cleared (0 ledgers)
- [ ] Tally is running
- [ ] Company is loaded in Tally

After running sync, check:

- [ ] Server logs show "XML (CORRECT)"
- [ ] Response has 3,812 `<FLDNAME>` tags
- [ ] Parser count matches expected count
- [ ] Database has 3,812 ledgers
- [ ] Files saved in `logs/` folder

---

## 🔧 Advanced Debugging Options

### **Option 1: Redis Caching (Future)**
```python
# Save response to Redis for analysis
import redis
r = redis.Redis()
r.set('tally_response', response)
r.expire('tally_response', 3600)  # 1 hour
```

### **Option 2: Bulk Insert (Already Implemented)**
```python
# Current: One-by-one insert with progress logging
# Logs every 500 records
if inserted % 500 == 0:
    logger.info(f"Inserted {inserted} ledgers...")
```

### **Option 3: Database Transaction**
```python
# Already using commit after all inserts
self.db.commit()
```

---

## 📊 Performance Metrics

**Expected Times:**
- TDL Generation: < 1 second
- Tally Response: 5-10 seconds
- Parser: 2-5 seconds
- Database Insert: 10-20 seconds
- **Total: 20-35 seconds for 3,812 ledgers**

---

## 🎯 Next Steps

1. **Restart server** (to load new debug code)
2. **Run sync** from UI
3. **Check server logs** for detailed output
4. **Verify files** in `logs/` folder
5. **Run verification** script

---

**All debugging tools are now in place!** 🔍
