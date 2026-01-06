# 📋 Voucher Entries Implementation - Complete TODO

## ✅ POC Results

```
✅ Tally returns voucher with ledger entries
✅ Structure: <VOUCHER> → <ALLLEDGERENTRIES.LIST>
✅ Fields: LEDGERNAME, AMOUNT
✅ Response Size: 2.5 MB for 59 vouchers
```

---

## 📝 Complete TODO List

### **Phase 1: TDL Generator** ⏳

**Task:** Update `generate_voucher_xml()` to use Collection type

**Changes:**
```xml
<TYPE>Collection</TYPE>
<COLLECTION NAME="VoucherCollection">
    <TYPE>Voucher</TYPE>
    <FETCH>*, AllLedgerEntries.*</FETCH>
</COLLECTION>
```

**Issues to Consider:**
- ✅ XML format (not CSV)
- ✅ Fetch ledger entries with `AllLedgerEntries.*`
- ✅ Date range parameters

---

### **Phase 2: Parser** ⏳

**Task:** Create parser for voucher with ledger entries

**New Method:** `parse_voucher_with_entries()`

**Structure:**
```python
{
    'voucher': {
        'guid': '...',
        'date': '...',
        'voucher_type': '...',
        ...
    },
    'entries': [
        {'ledger': 'Cash', 'amount': -10000},
        {'ledger': 'Party', 'amount': 10000}
    ]
}
```

**Issues to Consider:**
- ✅ Parse nested XML structure
- ✅ Extract ALLLEDGERENTRIES.LIST
- ✅ Handle empty values → ''
- ✅ Amount: negative = Dr, positive = Cr

---

### **Phase 3: Sync Service** ⏳

**Task:** Update `_sync_vouchers()` to insert ledger entries

**Steps:**
1. Parse vouchers with entries
2. Insert voucher header → `trn_voucher`
3. Insert ledger entries → `trn_accounting`
4. Commit transaction

**SQL:**
```sql
INSERT INTO trn_accounting (guid, ledger, amount, amount_forex, currency)
VALUES (:guid, :ledger, :amount, :amount_forex, :currency)
```

**Issues to Consider:**
- ✅ Transaction: Insert voucher + entries together
- ✅ Delete old entries before insert
- ✅ Handle errors gracefully
- ✅ Log progress

---

### **Phase 4: API Enhancement** ⏳

**Task:** Create endpoint to get voucher with entries

**New Endpoint:** `GET /api/v1/vouchers/{guid}/details`

**Response:**
```json
{
    "voucher": {...},
    "entries": [
        {"ledger": "Cash", "amount": -10000, "type": "Dr"},
        {"ledger": "Party", "amount": 10000, "type": "Cr"}
    ],
    "total_dr": 10000,
    "total_cr": 10000
}
```

**Issues to Consider:**
- ✅ Join trn_voucher + trn_accounting
- ✅ Calculate Dr/Cr totals
- ✅ Format amounts properly

---

### **Phase 5: UI Update** ⏳

**Task:** Update vouchers.html to show transaction view

**Features:**
1. Click voucher → Show modal with entries
2. Display Dr/Cr entries
3. Show totals
4. Tally-like layout

**Layout:**
```
Voucher: Payment #172 (9-May-2025)
Party: XYZ Company
Narration: Payment for invoice

Ledger Entries:
┌─────────────────────┬──────────┬──────────┐
│ Ledger              │ Debit    │ Credit   │
├─────────────────────┼──────────┼──────────┤
│ Cash A/c            │ 10,000   │          │
│ XYZ Company         │          │ 10,000   │
├─────────────────────┼──────────┼──────────┤
│ Total               │ 10,000   │ 10,000   │
└─────────────────────┴──────────┴──────────┘
```

**Issues to Consider:**
- ✅ Modal popup for details
- ✅ Format amounts with commas
- ✅ Show Dr/Cr properly
- ✅ Responsive design

---

## 🎯 Implementation Order

1. ✅ POC - Verify Tally structure
2. ⏳ Update TDL Generator
3. ⏳ Create new parser method
4. ⏳ Update sync service
5. ⏳ Test sync (verify trn_accounting populated)
6. ⏳ Create API endpoint
7. ⏳ Update UI
8. ⏳ Test complete flow

---

## ⚠️ Known Issues to Avoid

**From Previous Experience:**
1. ✅ CSV → XML format
2. ✅ Empty values → return ''
3. ✅ Use re.findall() not line-by-line
4. ✅ Transaction safety (commit/rollback)
5. ✅ Large response size (2.5 MB)
6. ✅ Server caching - restart without --reload

---

## 📊 Expected Results

**After Implementation:**
```
✅ trn_voucher: 262 records (headers)
✅ trn_accounting: ~500+ records (ledger entries)
✅ API: Returns voucher with entries
✅ UI: Shows Tally-like transaction view
```

---

**Ready to start! Following this TODO systematically.** 🚀
