# 📁 Complete Log Files Guide

## 📂 All Files in `logs/` Folder

Sync run केल्यावर हे सर्व files automatically create होतील:

```
logs/
├── tallybi_20260106.log                    - All terminal logs (daily)
├── tallybi_20260106.log.1                  - Backup (if > 10MB)
├── tdl_request_20260106_125530.xml         - TDL sent to Tally
└── tally_response_20260106_125530.xml      - Response from Tally
```

---

## 📄 File 1: Terminal Logs

**Name:** `tallybi_YYYYMMDD.log`

**Contains:** All terminal output (console logs)

**Features:**
- ✅ Daily timestamped (one file per day)
- ✅ Rotating (max 10MB per file)
- ✅ 5 backups kept (.log.1, .log.2, etc.)
- ✅ UTF-8 encoding

**Example Content:**
```
2026-01-06 12:55:30,123 - tallybi - INFO - ================================================================================
2026-01-06 12:55:30,124 - tallybi - INFO - SYNCING LEDGERS - DETAILED DEBUG MODE
2026-01-06 12:55:30,125 - tallybi - INFO - ================================================================================
2026-01-06 12:55:30,126 - tallybi - INFO - Step 1: Generating TDL XML...
2026-01-06 12:55:30,127 - tallybi - INFO - Generated XML length: 5495 chars
2026-01-06 12:55:30,128 - tallybi - INFO - TDL Format: XML (CORRECT)
2026-01-06 12:55:30,129 - tallybi - INFO - TDL saved to: logs/tdl_request_20260106_125530.xml
2026-01-06 12:55:35,456 - tallybi - INFO - Step 2: Fetching from Tally...
2026-01-06 12:55:35,457 - tallybi - INFO - Received response length: 829232 chars
2026-01-06 12:55:35,458 - tallybi - INFO - Response size: 809.80 KB
2026-01-06 12:55:35,459 - tallybi - INFO - Response saved to: logs/tally_response_20260106_125530.xml
2026-01-06 12:55:35,460 - tallybi - INFO - <FLDNAME> tags in response: 3812
2026-01-06 12:55:35,461 - tallybi - INFO - Step 3: Parsing response...
2026-01-06 12:55:35,462 - tallybi - INFO - Parser method: TallyParser.parse_ledgers()
2026-01-06 12:55:37,789 - tallybi - INFO - Parsed ledgers count: 3812
2026-01-06 12:55:37,790 - tallybi - INFO - Expected count: 3812
2026-01-06 12:55:37,791 - tallybi - INFO - Parser count matches response tags!
2026-01-06 12:55:37,792 - tallybi - INFO - First ledger sample: {'guid': '...', 'name': '001-Ganesh Chavan'}
2026-01-06 12:55:37,793 - tallybi - INFO - Last ledger sample: {'guid': '...', 'name': 'Zuber'}
2026-01-06 12:55:37,794 - tallybi - INFO - Step 4: Clearing existing data...
2026-01-06 12:55:37,795 - tallybi - INFO - Deleted 0 existing records
2026-01-06 12:55:37,796 - tallybi - INFO - Step 5: Inserting new data...
2026-01-06 12:55:38,123 - tallybi - INFO - Inserted 500 ledgers...
2026-01-06 12:55:38,456 - tallybi - INFO - Inserted 1000 ledgers...
2026-01-06 12:55:38,789 - tallybi - INFO - Inserted 1500 ledgers...
...
2026-01-06 12:55:42,123 - tallybi - INFO - Step 6: Committing to database...
2026-01-06 12:55:42,456 - tallybi - INFO - Successfully synced 3812 ledgers
2026-01-06 12:55:42,789 - tallybi - INFO - Verified: 3812 ledgers in database
```

---

## 📄 File 2: TDL Request

**Name:** `tdl_request_TIMESTAMP.xml`

**Contains:** Complete TDL XML sent to Tally

**Size:** ~5-6 KB

**Check for:**
```xml
<SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
```

---

## 📄 File 3: Tally Response

**Name:** `tally_response_TIMESTAMP.xml`

**Contains:** Complete XML response from Tally

**Size:** ~800 KB (for 3,812 ledgers)

**Check for:**
```xml
<FLDNAME>Ledger 1</FLDNAME>
<FLDNAME>Ledger 2</FLDNAME>
...
(3,812 times)
```

---

## 🔍 How to Use Log Files

### **1. Check Terminal Logs**

```powershell
# View latest log
Get-Content logs\tallybi_20260106.log -Tail 50

# Search for errors
Select-String -Path logs\tallybi_20260106.log -Pattern "ERROR"

# Search for specific step
Select-String -Path logs\tallybi_20260106.log -Pattern "Step 3"
```

### **2. Verify Sync Success**

```powershell
# Check if sync completed
Select-String -Path logs\tallybi_20260106.log -Pattern "Successfully synced"

# Check final count
Select-String -Path logs\tallybi_20260106.log -Pattern "Verified:"
```

### **3. Find Issues**

```powershell
# Check for parser mismatch
Select-String -Path logs\tallybi_20260106.log -Pattern "PARSER MISMATCH"

# Check for CSV format
Select-String -Path logs\tallybi_20260106.log -Pattern "CSV"

# Check for errors
Select-String -Path logs\tallybi_20260106.log -Pattern "ERROR|Failed"
```

---

## 📊 Log File Rotation

**Automatic Rotation:**
- Max file size: 10 MB
- Backups kept: 5
- Naming: `.log.1`, `.log.2`, etc.

**Example:**
```
tallybi_20260106.log      - Current (8 MB)
tallybi_20260106.log.1    - Backup 1 (10 MB)
tallybi_20260106.log.2    - Backup 2 (10 MB)
```

When current file reaches 10MB:
```
tallybi_20260106.log      - New (0 MB)
tallybi_20260106.log.1    - Old current (10 MB)
tallybi_20260106.log.2    - Old backup 1 (10 MB)
```

---

## 🎯 Quick Debug Workflow

### **After Sync:**

1. **Check terminal log:**
```powershell
Get-Content logs\tallybi_20260106.log -Tail 100
```

2. **Verify format:**
```powershell
Select-String -Path logs\tallybi_20260106.log -Pattern "TDL Format"
# Should show: TDL Format: XML (CORRECT)
```

3. **Check counts:**
```powershell
Select-String -Path logs\tallybi_20260106.log -Pattern "tags in response|Parsed ledgers count|Verified:"
```

4. **Check response file:**
```powershell
(Get-Content logs\tally_response_*.xml -Raw).Split('<FLDNAME>').Count - 1
# Should show: 3812
```

---

## 📁 File Cleanup

**Manual cleanup (optional):**
```powershell
# Delete logs older than 7 days
Get-ChildItem logs\*.log* | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-7)} | Remove-Item

# Delete XML files older than 3 days
Get-ChildItem logs\*.xml | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-3)} | Remove-Item
```

---

## ✅ Success Indicators in Logs

Look for these lines:
```
✅ TDL Format: XML (CORRECT)
✅ <FLDNAME> tags in response: 3812
✅ Parsed ledgers count: 3812
✅ Parser count matches response tags!
✅ Successfully synced 3812 ledgers
✅ Verified: 3812 ledgers in database
```

---

## ❌ Error Indicators in Logs

Watch for these:
```
❌ TDL Format: CSV (OLD - WILL TRUNCATE!)
❌ PARSER MISMATCH! Expected 3812, got 619
❌ ERROR: ...
❌ Failed to insert ledger ...
```

---

**सर्व logs files मध्ये save होतात - analyze करायला सोपे!** 📁
