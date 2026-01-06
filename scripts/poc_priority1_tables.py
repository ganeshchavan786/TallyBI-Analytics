"""
POC: Test Priority 1 Transaction Tables
Purpose: Verify Tally returns inventory, bill, and bank details with vouchers
"""
import requests
from datetime import datetime

print("=" * 80)
print("POC: Priority 1 Transaction Tables (Inventory, Bill, Bank)")
print("=" * 80)

# TDL to fetch vouchers with ALL nested collections
tdl_xml = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Collection</TYPE>
        <ID>VoucherCollection</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
                <SVFROMDATE TYPE="Date">1-Apr-2025</SVFROMDATE>
                <SVTODATE TYPE="Date">10-Apr-2025</SVTODATE>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <COLLECTION NAME="VoucherCollection">
                        <TYPE>Voucher</TYPE>
                        <FETCH>*, AllLedgerEntries.*, AllInventoryEntries.*, BillAllocations.*, BankAllocations.*</FETCH>
                        <FILTER>NotCancelled</FILTER>
                    </COLLECTION>
                    <SYSTEM TYPE="Formulae" NAME="NotCancelled">NOT $IsCancelled AND NOT $IsOptional</SYSTEM>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

print(f"\n[Step 1] Sending request to Tally...")
print(f"Date Range: 1-Apr-2025 to 10-Apr-2025")
print(f"Fetching: Vouchers + Ledger + Inventory + Bill + Bank")

try:
    response = requests.post(
        "http://localhost:9000",
        data=tdl_xml.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=60
    )
    
    print(f"\nResponse Status: {response.status_code}")
    print(f"Response Size: {len(response.text)} chars ({len(response.text)/1024:.2f} KB)")
    
    # Save response
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"logs/poc_priority1_{timestamp}.xml"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(response.text)
    
    print(f"Response saved to: {filename}")
    
    # Analyze structure
    print("\n[Step 2] Analyzing Response Structure...")
    
    xml_content = response.text
    
    # Count important tags
    tags = {
        'VOUCHER': xml_content.count('<VOUCHER>'),
        'ALLLEDGERENTRIES.LIST': xml_content.count('<ALLLEDGERENTRIES.LIST>'),
        'ALLINVENTORYENTRIES.LIST': xml_content.count('<ALLINVENTORYENTRIES.LIST>'),
        'BILLALLOCATIONS.LIST': xml_content.count('<BILLALLOCATIONS.LIST>'),
        'BANKALLOCATIONS.LIST': xml_content.count('<BANKALLOCATIONS.LIST>'),
    }
    
    print("\nTag Counts:")
    for tag, count in tags.items():
        status = "FOUND" if count > 0 else "NOT FOUND"
        print(f"  {tag:30} : {count:>4} [{status}]")
    
    # Find sample inventory entry
    print("\n[Step 3] Sample Inventory Entry...")
    import re
    
    inv_entries = re.findall(r'<ALLINVENTORYENTRIES\.LIST>(.*?)</ALLINVENTORYENTRIES\.LIST>', xml_content, re.DOTALL)
    
    if inv_entries:
        print(f"\nFound {len(inv_entries)} inventory entries")
        print("\nFirst inventory entry (first 500 chars):")
        print(inv_entries[0][:500])
        
        # Extract key fields
        sample = inv_entries[0]
        item = re.search(r'<STOCKITEMNAME>(.*?)</STOCKITEMNAME>', sample)
        qty = re.search(r'<ACTUALQTY[^>]*>(.*?)</ACTUALQTY>', sample)
        rate = re.search(r'<RATE[^>]*>(.*?)</RATE>', sample)
        amount = re.search(r'<AMOUNT>(.*?)</AMOUNT>', sample)
        
        print("\nExtracted Fields:")
        if item: print(f"  Item: {item.group(1)}")
        if qty: print(f"  Quantity: {qty.group(1)}")
        if rate: print(f"  Rate: {rate.group(1)}")
        if amount: print(f"  Amount: {amount.group(1)}")
    else:
        print("No inventory entries found in response")
    
    # Find sample bill allocation
    print("\n[Step 4] Sample Bill Allocation...")
    
    bill_entries = re.findall(r'<BILLALLOCATIONS\.LIST>(.*?)</BILLALLOCATIONS\.LIST>', xml_content, re.DOTALL)
    
    if bill_entries:
        print(f"\nFound {len(bill_entries)} bill allocations")
        print("\nFirst bill allocation (first 500 chars):")
        print(bill_entries[0][:500])
        
        # Extract key fields
        sample = bill_entries[0]
        name = re.search(r'<NAME>(.*?)</NAME>', sample)
        billtype = re.search(r'<BILLTYPE>(.*?)</BILLTYPE>', sample)
        amount = re.search(r'<AMOUNT>(.*?)</AMOUNT>', sample)
        
        print("\nExtracted Fields:")
        if name: print(f"  Bill Name: {name.group(1)}")
        if billtype: print(f"  Bill Type: {billtype.group(1)}")
        if amount: print(f"  Amount: {amount.group(1)}")
    else:
        print("No bill allocations found in response")
    
    # Find sample bank allocation
    print("\n[Step 5] Sample Bank Allocation...")
    
    bank_entries = re.findall(r'<BANKALLOCATIONS\.LIST>(.*?)</BANKALLOCATIONS\.LIST>', xml_content, re.DOTALL)
    
    if bank_entries:
        print(f"\nFound {len(bank_entries)} bank allocations")
        print("\nFirst bank allocation (first 500 chars):")
        print(bank_entries[0][:500])
        
        # Extract key fields
        sample = bank_entries[0]
        trans_type = re.search(r'<TRANSACTIONTYPE>(.*?)</TRANSACTIONTYPE>', sample)
        inst_num = re.search(r'<INSTRUMENTNUMBER>(.*?)</INSTRUMENTNUMBER>', sample)
        bank_name = re.search(r'<BANKNAME>(.*?)</BANKNAME>', sample)
        amount = re.search(r'<AMOUNT>(.*?)</AMOUNT>', sample)
        
        print("\nExtracted Fields:")
        if trans_type: print(f"  Transaction Type: {trans_type.group(1)}")
        if inst_num: print(f"  Instrument Number: {inst_num.group(1)}")
        if bank_name: print(f"  Bank Name: {bank_name.group(1)}")
        if amount: print(f"  Amount: {amount.group(1)}")
    else:
        print("No bank allocations found in response")
    
    # Summary
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    
    print("\nKey Findings:")
    print(f"1. Vouchers: {tags['VOUCHER']}")
    print(f"2. Ledger Entries: {tags['ALLLEDGERENTRIES.LIST']}")
    print(f"3. Inventory Entries: {tags['ALLINVENTORYENTRIES.LIST']}")
    print(f"4. Bill Allocations: {tags['BILLALLOCATIONS.LIST']}")
    print(f"5. Bank Allocations: {tags['BANKALLOCATIONS.LIST']}")
    
    print("\nNext Steps:")
    if tags['ALLINVENTORYENTRIES.LIST'] > 0:
        print("  - Implement trn_inventory parser and sync")
    if tags['BILLALLOCATIONS.LIST'] > 0:
        print("  - Implement trn_bill parser and sync")
    if tags['BANKALLOCATIONS.LIST'] > 0:
        print("  - Implement trn_bank parser and sync")
    
    if all(v == 0 for k, v in tags.items() if k != 'VOUCHER' and k != 'ALLLEDGERENTRIES.LIST'):
        print("  ⚠️  No additional data found - may need to:")
        print("     1. Check if vouchers have inventory/bill/bank details")
        print("     2. Try different date range")
        print("     3. Verify TDL FETCH syntax")
    
except requests.exceptions.ConnectionError:
    print("\nERROR: Cannot connect to Tally!")
    print("Please ensure:")
    print("1. Tally is running")
    print("2. Company is loaded")
    print("3. Tally is listening on port 9000")
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
