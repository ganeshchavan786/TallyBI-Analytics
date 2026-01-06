# 📁 Sync Debug Files - Complete Guide

## 📂 Files Location: `logs/` Folder

Sync run केल्यावर automatically हे files create होतील:

```
logs/
├── tdl_request_20260106_125500.xml     - TDL XML sent to Tally
└── tally_response_20260106_125500.xml  - Full response from Tally
```

**Timestamp format:** `YYYYMMDD_HHMMSS`

---

## 📄 File 1: TDL Request

**Name:** `tdl_request_TIMESTAMP.xml`

**Contains:** Complete TDL XML sent to Tally

**What to Check:**

### 1. Export Format
```xml
<STATICVARIABLES>
    <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>  ← Should be XML
</STATICVARIABLES>
```

**✅ Correct:** `$$SysName:XML`  
**❌ Wrong:** `$$SysName:CSV`

### 2. Fields Requested
```xml
<LINE NAME="LedgerLine">
    <FIELDS>FldGuid,FldName,FldParent,FldEmail,FldMobile,...</FIELDS>
</LINE>
```

**Check:** All 30 field names present

### 3. Collection Type
```xml
<COLLECTION NAME="Ledger">
    <TYPE>Ledger</TYPE>
</COLLECTION>
```

---

## 📄 File 2: Tally Response

**Name:** `tally_response_TIMESTAMP.xml`

**Contains:** Complete XML response from Tally with all ledgers

**What to Check:**

### 1. Response Structure
```xml
<ENVELOPE>
    <FLDGUID>guid-1</FLDGUID>
    <FLDNAME>Ledger 1</FLDNAME>
    <FLDEMAIL>email@example.com</FLDEMAIL>
    ...
    <FLDGUID>guid-2</FLDGUID>
    <FLDNAME>Ledger 2</FLDNAME>
    ...
</ENVELOPE>
```

### 2. Count Tags
```bash
# Windows PowerShell
(Get-Content logs\tally_response_*.xml -Raw).Split('<FLDNAME>').Count - 1

# Expected: 3812
```

### 3. Sample Data
Search for specific ledger:
```xml
<FLDNAME>ABC Company</FLDNAME>
<FLDEMAIL>abc@example.com</FLDEMAIL>
<FLDMOBILE>9876543210</FLDMOBILE>
```

---

## 🔍 How to Analyze Files

### **Method 1: Text Editor**
```
1. Open file in Notepad++ or VS Code
2. Search for <FLDNAME>
3. Count occurrences (Ctrl+F → Find All)
4. Expected: 3,812 matches
```

### **Method 2: PowerShell**
```powershell
# Count FLDNAME tags
$content = Get-Content "logs\tally_response_20260106_125500.xml" -Raw
$count = ([regex]::Matches($content, '<FLDNAME>')).Count
Write-Output "Total ledgers: $count"

# Expected output: Total ledgers: 3812
```

### **Method 3: Python Script**
```python
import re

with open('logs/tally_response_20260106_125500.xml', 'r', encoding='utf-8') as f:
    content = f.read()

count = len(re.findall(r'<FLDNAME>', content))
print(f"Total ledgers: {count}")

# Expected: Total ledgers: 3812
```

---

## 📊 File Size Reference

**Normal Sizes:**

| File | Size | Records |
|------|------|---------|
| TDL Request | ~5-6 KB | N/A |
| Tally Response (CSV) | ~400 KB | 619 (truncated) |
| Tally Response (XML) | ~800 KB | 3,812 (complete) |

**If response is ~400 KB → CSV format (problem!)**  
**If response is ~800 KB → XML format (correct!)**

---

## 🐛 Debugging Scenarios

### **Scenario 1: Only 619 Ledgers**

**Check TDL Request File:**
```xml
<SVEXPORTFORMAT>$$SysName:CSV</SVEXPORTFORMAT>  ← Problem!
```

**Solution:** Change to XML in `app/core/tdl_generator.py:40`

---

### **Scenario 2: Response Has 3,812 but DB Has 619**

**Check Response File:**
```bash
# Count in file
(Get-Content logs\tally_response_*.xml -Raw).Split('<FLDNAME>').Count - 1
# Output: 3812  ← Response is correct
```

**Problem:** Parser not extracting all records

**Solution:** Check `app/core/tally_parser.py` uses `re.findall()`

---

### **Scenario 3: Parser Works but Insert Fails**

**Check Server Logs:**
```
Parsed ledgers count: 3812  ← Parser OK
Inserted 500 ledgers...
Inserted 619 ledgers...
[No more progress]  ← Insert stopped
```

**Problem:** Database error or transaction issue

**Solution:** Check database locks, permissions

---

## 📋 Quick Verification Checklist

After sync, verify:

- [ ] Files created in `logs/` folder
- [ ] TDL request has `$$SysName:XML`
- [ ] Response file size ~800 KB
- [ ] Response has 3,812 `<FLDNAME>` tags
- [ ] Server logs show "Parsed 3812"
- [ ] Server logs show "Verified: 3812 in database"
- [ ] `verify_ledger_structure.py` shows 3,812

---

## 🎯 File Retention

**Auto-cleanup:** Not implemented (files accumulate)

**Manual cleanup:**
```powershell
# Delete old log files (older than 7 days)
Get-ChildItem logs\*.xml | Where-Object {$_.LastWriteTime -lt (Get-Date).AddDays(-7)} | Remove-Item
```

---

## 📁 Example File Names

```
logs/tdl_request_20260106_125530.xml
logs/tally_response_20260106_125530.xml

logs/tdl_request_20260106_143022.xml
logs/tally_response_20260106_143022.xml
```

**Each sync creates new files with timestamp**

---

**Files तुम्हाला offline analyze करायला मदत करतील!** 📁
