# Tally Data Sync - Complete Guide

## 🔄 Tally कडून Data कसा येतो?

### **Overview:**
TallyBI application **Tally XML Server** वापरून Tally Prime मधून data fetch करते.

---

## 📡 Sync Process (Step-by-Step)

```
┌─────────────────────────────────────────────────────┐
│ 1. Tally XML Server Enable करा                     │
│    (Tally Prime > F11 > Features > Enable)         │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ 2. TallyBI Application TDL XML Request तयार करते   │
│    (XML format मध्ये काय data हवा ते specify)      │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ 3. HTTP POST Request Tally ला (Port 9000)          │
│    XML payload send होते                           │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ 4. Tally XML Response परत देते                     │
│    (Requested data XML format मध्ये)                │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ 5. TallyBI XML Parse करते                          │
│    (XML → Python Dictionary → Database)             │
└──────────────┬──────────────────────────────────────┘
               │
┌──────────────▼──────────────────────────────────────┐
│ 6. SQLite Database मध्ये Save होते                 │
│    (Bulk Insert for fast loading)                  │
└─────────────────────────────────────────────────────┘
```

---

## 🔧 Technical Details

### **1. Tally XML Server**

**काय आहे:**
- Tally Prime मध्ये built-in HTTP server
- Port 9000 वर listen करतो
- XML format मध्ये data देतो/घेतो

**Enable कसं करायचं:**
```
Tally Prime मध्ये:
1. Press F11 (Features)
2. Go to "Features" section
3. Enable "Tally.NET Server"
4. Set Port: 9000
5. Save (Ctrl+A)
```

**Test करायचं:**
```bash
# Browser मध्ये open करा:
http://localhost:9000

# किंवा curl वापरा:
curl http://localhost:9000
```

---

### **2. TDL (Tally Definition Language)**

**काय आहे:**
- Tally ची query language
- XML format मध्ये लिहिली जाते
- Specify करते काय data हवा

**Example - Ledger List मागायचा:**
```xml
<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>LedgerList</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="LedgerReport">
                        <FORMS>LedgerForm</FORMS>
                    </REPORT>
                    
                    <FORM NAME="LedgerForm">
                        <PARTS>LedgerPart</PARTS>
                    </FORM>
                    
                    <PART NAME="LedgerPart">
                        <LINES>LedgerLine</LINES>
                        <REPEAT>LedgerLine : Ledger</REPEAT>
                        <SCROLLED>Vertical</SCROLLED>
                    </PART>
                    
                    <LINE NAME="LedgerLine">
                        <FIELDS>FldGuid, FldName, FldParent, FldBalance</FIELDS>
                    </LINE>
                    
                    <FIELD NAME="FldGuid">
                        <SET>$Guid</SET>
                    </FIELD>
                    
                    <FIELD NAME="FldName">
                        <SET>$Name</SET>
                    </FIELD>
                    
                    <FIELD NAME="FldParent">
                        <SET>$Parent</SET>
                    </FIELD>
                    
                    <FIELD NAME="FldBalance">
                        <SET>$OpeningBalance</SET>
                    </FIELD>
                    
                    <COLLECTION NAME="Ledger">
                        <TYPE>Ledger</TYPE>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>
```

---

### **3. XML Response from Tally**

**Tally काय परत देतो:**
```xml
<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <LEDGER>
        <GUID>abc-123-def-456</GUID>
        <NAME>Cash</NAME>
        <PARENT>Cash-in-Hand</PARENT>
        <OPENINGBALANCE>50000.00</OPENINGBALANCE>
    </LEDGER>
    <LEDGER>
        <GUID>xyz-789-pqr-012</GUID>
        <NAME>Bank Account</NAME>
        <PARENT>Bank Accounts</PARENT>
        <OPENINGBALANCE>100000.00</OPENINGBALANCE>
    </LEDGER>
    <!-- More ledgers... -->
</ENVELOPE>
```

---

### **4. Python Code (How it Works)**

**Step 1: Send Request to Tally**
```python
import httpx

async def fetch_ledgers_from_tally():
    # TDL XML request
    xml_request = """<?xml version="1.0" encoding="utf-8"?>
    <ENVELOPE>
        <!-- TDL XML here -->
    </ENVELOPE>"""
    
    # Send to Tally
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:9000",
            content=xml_request.encode('utf-16'),
            headers={'Content-Type': 'text/xml; charset=utf-16'}
        )
        
        return response.text  # XML response
```

**Step 2: Parse XML Response**
```python
from lxml import etree

def parse_ledger_xml(xml_string):
    root = etree.fromstring(xml_string.encode('utf-8'))
    
    ledgers = []
    for ledger_elem in root.findall('.//LEDGER'):
        ledger = {
            'guid': ledger_elem.find('GUID').text,
            'name': ledger_elem.find('NAME').text,
            'parent': ledger_elem.find('PARENT').text,
            'opening_balance': float(ledger_elem.find('OPENINGBALANCE').text)
        }
        ledgers.append(ledger)
    
    return ledgers
```

**Step 3: Save to Database**
```python
from sqlalchemy import text

def save_ledgers_to_db(ledgers, db_session):
    # Bulk insert
    for ledger in ledgers:
        query = text("""
            INSERT INTO mst_ledger (guid, name, parent, opening_balance)
            VALUES (:guid, :name, :parent, :opening_balance)
        """)
        db_session.execute(query, ledger)
    
    db_session.commit()
```

---

## 📊 Data Flow Diagram

```
┌─────────────┐
│ Tally Prime │
│  (Company)  │
└──────┬──────┘
       │ XML Server (Port 9000)
       │
       ▼
┌─────────────────────────┐
│  TallyBI Application    │
│  ┌──────────────────┐   │
│  │ TallyClient      │   │  1. Generate TDL XML
│  │ (tally_client.py)│───┼──► 2. Send HTTP POST
│  └────────┬─────────┘   │  3. Receive XML Response
│           │             │
│           ▼             │
│  ┌──────────────────┐   │
│  │ XML Parser       │   │  4. Parse XML
│  │ (xml_parser.py)  │───┼──► 5. Extract Data
│  └────────┬─────────┘   │
│           │             │
│           ▼             │
│  ┌──────────────────┐   │
│  │ Repository       │   │  6. Bulk Insert
│  │ (repositories/)  │───┼──► 7. Save to DB
│  └────────┬─────────┘   │
└───────────┼─────────────┘
            │
            ▼
    ┌──────────────┐
    │ SQLite DB    │
    │ (tally.db)   │
    └──────────────┘
```

---

## 🎯 Configuration (YAML File)

**`tally_config.yaml` - काय data sync करायचा ते define करतो:**

```yaml
master:
  - name: mst_ledger           # Table name
    collection: Ledger         # Tally collection
    fields:
      - name: guid
        field: Guid
        type: text
      - name: name
        field: Name
        type: text
      - name: parent
        field: Parent
        type: text
      - name: opening_balance
        field: OpeningBalance
        type: amount

  - name: mst_group
    collection: Group
    fields:
      - name: guid
        field: Guid
        type: text
      - name: name
        field: Name
        type: text

transaction:
  - name: trn_voucher
    collection: Voucher
    fields:
      - name: guid
        field: Guid
        type: text
      - name: date
        field: Date
        type: date
      - name: voucher_type
        field: VoucherTypeName
        type: text
      - name: voucher_number
        field: VoucherNumber
        type: text
```

---

## 🔄 Sync Types

### **1. Full Sync**
**काय होतं:**
- सगळा data fresh fetch होतो
- Database tables truncate होतात
- सगळा data नव्याने insert होतो

**कधी वापरायचं:**
- First time setup
- Data corruption झाल्यावर
- Complete refresh हवा असेल

**Command:**
```bash
POST /api/v1/sync/full
{
    "company": "Your Company Name",
    "from_date": "2025-04-01",
    "to_date": "2026-03-31"
}
```

---

### **2. Incremental Sync**
**काय होतं:**
- फक्त changed data fetch होतो
- AlterID वापरून changes detect होतात
- फक्त new/modified/deleted records update होतात

**कधी वापरायचं:**
- Daily/hourly sync साठी
- Large database असेल
- Network bandwidth save करायचा असेल

**Command:**
```bash
POST /api/v1/sync/incremental
{
    "company": "Your Company Name"
}
```

**How it detects changes:**
```python
# Tally मध्ये प्रत्येक company ची AlterID असते
# Master data changes: AltMstId
# Transaction changes: AltVchId

# Last sync ची AlterID database मध्ये save असते
last_alter_id = get_from_db("Last AlterID Master")

# Current AlterID Tally मधून fetch करतो
current_alter_id = fetch_from_tally("$AltMstId")

# Compare
if current_alter_id > last_alter_id:
    # Changes detected!
    # Fetch only changed records
    fetch_changed_records(last_alter_id, current_alter_id)
```

---

## 🛠️ Implementation Status

### **✅ Currently Working:**
- Database schema ready
- API endpoints created
- Frontend UI ready
- Repository layer implemented

### **⚠️ Not Yet Implemented:**
- Tally XML communication
- TDL XML generation
- XML parsing logic
- Actual sync execution

### **📝 Need to Implement:**

**File: `app/services/tally_client.py`**
```python
# TODO: Implement these methods:
async def send_request(xml_payload)      # Send XML to Tally
async def get_company_list()             # Fetch company names
async def get_alter_id(company)          # Get current AlterID
async def fetch_ledgers(from_date, to_date)  # Fetch ledger data
async def fetch_vouchers(from_date, to_date) # Fetch voucher data
```

**File: `app/services/tally_sync_service.py`**
```python
# TODO: Implement these methods:
async def full_sync(company, from_date, to_date)
    # 1. Connect to Tally
    # 2. Generate TDL XML for each table
    # 3. Fetch data
    # 4. Parse XML
    # 5. Save to database
    # 6. Update sync metadata

async def incremental_sync(company)
    # 1. Get last AlterID from DB
    # 2. Get current AlterID from Tally
    # 3. If changed, fetch modified records
    # 4. Update/Insert/Delete in DB
    # 5. Update AlterID in DB
```

---

## 📋 Step-by-Step Implementation Guide

### **Phase 1: Basic Tally Connection** ✅ (Ready to implement)

**1. Test Tally Connection:**
```python
# File: app/services/tally_client.py

async def test_connection(self) -> bool:
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(f"http://{self.server}:{self.port}")
            return response.status_code == 200
    except:
        return False
```

**2. Get Company List:**
```python
async def get_company_list(self) -> list:
    xml_request = """<?xml version="1.0" encoding="utf-8"?>
    <ENVELOPE>
        <HEADER>
            <VERSION>1</VERSION>
            <TALLYREQUEST>Export</TALLYREQUEST>
            <TYPE>Data</TYPE>
            <ID>CompanyList</ID>
        </HEADER>
        <BODY>
            <DESC>
                <STATICVARIABLES>
                    <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
                </STATICVARIABLES>
                <TDL>
                    <TDLMESSAGE>
                        <REPORT NAME="CompanyList">
                            <FORMS>CompanyForm</FORMS>
                        </REPORT>
                        <FORM NAME="CompanyForm">
                            <PARTS>CompanyPart</PARTS>
                        </FORM>
                        <PART NAME="CompanyPart">
                            <LINES>CompanyLine</LINES>
                            <REPEAT>CompanyLine : Company</REPEAT>
                        </PART>
                        <LINE NAME="CompanyLine">
                            <FIELDS>FldName</FIELDS>
                        </LINE>
                        <FIELD NAME="FldName">
                            <SET>$Name</SET>
                        </FIELD>
                        <COLLECTION NAME="Company">
                            <TYPE>Company</TYPE>
                        </COLLECTION>
                    </TDLMESSAGE>
                </TDL>
            </DESC>
        </BODY>
    </ENVELOPE>"""
    
    response = await self.send_request(xml_request)
    # Parse and return company names
    return parse_company_list(response)
```

---

### **Phase 2: Fetch Master Data**

**Example: Fetch Ledgers**
```python
async def fetch_ledgers(self, company: str = None) -> list:
    # Generate TDL XML
    xml_request = generate_ledger_xml(company)
    
    # Send to Tally
    response = await self.send_request(xml_request)
    
    # Parse XML
    ledgers = parse_ledger_xml(response)
    
    return ledgers
```

---

### **Phase 3: Save to Database**

```python
async def sync_ledgers(self, company: str):
    # 1. Fetch from Tally
    ledgers = await tally_client.fetch_ledgers(company)
    
    # 2. Clear existing data (full sync)
    db.execute(text("DELETE FROM mst_ledger"))
    
    # 3. Bulk insert
    for ledger in ledgers:
        db.execute(text("""
            INSERT INTO mst_ledger (guid, name, parent, opening_balance)
            VALUES (:guid, :name, :parent, :opening_balance)
        """), ledger)
    
    db.commit()
```

---

## 🎯 Quick Implementation Checklist

**To make sync work, implement:**

- [ ] `TallyClient.send_request()` - HTTP POST to Tally
- [ ] `TallyClient.get_company_list()` - Fetch companies
- [ ] `TallyClient.fetch_ledgers()` - Fetch ledger data
- [ ] `TallyClient.fetch_vouchers()` - Fetch voucher data
- [ ] `XMLParser.parse_ledgers()` - Parse ledger XML
- [ ] `XMLParser.parse_vouchers()` - Parse voucher XML
- [ ] `TallySyncService.full_sync()` - Orchestrate full sync
- [ ] `TallySyncService.save_to_database()` - Bulk insert

---

## 📚 Reference: Tally Kida Project

**तुमच्या existing Tally Kida project मध्ये complete implementation आहे:**

**Files to refer:**
- `dist/tally.mjs` - Complete sync logic
- `dist/database.mjs` - Database operations
- `tally-export-config.yaml` - Data definition
- `database-structure.sql` - Schema

**Copy करू शकता:**
- TDL XML generation logic
- XML parsing code
- Bulk insert logic
- AlterID tracking

---

## 🎉 Summary

**Tally Sync काय करतो:**
1. ✅ Tally XML Server ला connect होतो
2. ✅ TDL XML request तयार करतो
3. ✅ Tally कडून XML response मिळतो
4. ✅ XML parse करून data extract करतो
5. ✅ SQLite database मध्ये save करतो
6. ✅ Frontend UI मध्ये display होतो

**सध्या काय आहे:**
- ✅ Database ready
- ✅ API endpoints ready
- ✅ Frontend UI ready
- ⚠️ Sync logic - placeholder (needs implementation)

**पुढे काय करायचं:**
- Implement `tally_client.py` methods
- Implement `tally_sync_service.py` methods
- Add XML parsing logic
- Test with real Tally data

---

**Want me to implement the actual sync functionality?** 🚀
