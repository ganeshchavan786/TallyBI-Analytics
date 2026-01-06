"""
POC V2: Test Tally Voucher with Ledger Entries - Correct TDL Structure
"""
import requests
import re
from datetime import datetime

print("=" * 80)
print("POC V2: Testing Tally Voucher with Ledger Entries (Correct TDL)")
print("=" * 80)

# Correct TDL structure for voucher with ledger entries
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
                    <COLLECTION NAME="VoucherCollection" ISMODIFY="No" ISFIXED="No" ISINITIALIZE="No" ISOPTION="No" ISINTERNAL="No">
                        <TYPE>Voucher</TYPE>
                        <FETCH>*, AllLedgerEntries.*</FETCH>
                        <FILTER>NotCancelled</FILTER>
                    </COLLECTION>
                    <SYSTEM TYPE="Formulae" NAME="NotCancelled">NOT $IsCancelled AND NOT $IsOptional</SYSTEM>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

print(f"\n[Step 1] Sending request to Tally...")
print(f"Date Range: 1-Apr-2025 to 10-Apr-2025 (limited for testing)")

try:
    response = requests.post(
        "http://localhost:9000",
        data=tdl_xml.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=60
    )
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Size: {len(response.text)} characters ({len(response.text)/1024:.2f} KB)")
    
    # Save response
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"logs/poc_voucher_entries_v2_{timestamp}.xml"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(response.text)
    
    print(f"Response saved to: {filename}")
    
    # Analyze structure
    print("\n[Step 2] Analyzing Response Structure...")
    
    xml_content = response.text
    
    # Count vouchers
    voucher_count = xml_content.count('<VOUCHER>')
    print(f"\nTotal Vouchers: {voucher_count}")
    
    # Find all XML tags
    all_tags = set(re.findall(r'<([A-Z][A-Z0-9.]+)>', xml_content))
    
    print(f"\nAll XML Tags Found: {len(all_tags)}")
    
    # Look for important tags
    important_tags = ['VOUCHER', 'GUID', 'DATE', 'VOUCHERTYPENAME', 'VOUCHERNUMBER', 
                      'PARTYLEDGERNAME', 'NARRATION', 'ALLLEDGERENTRIES.LIST',
                      'LEDGERNAME', 'AMOUNT']
    
    print("\nImportant Tags:")
    for tag in important_tags:
        count = xml_content.count(f'<{tag}>')
        if count > 0:
            print(f"  {tag:30} : {count} occurrences")
    
    # Extract first voucher structure
    print("\n[Step 3] First Voucher Structure...")
    
    voucher_match = re.search(r'<VOUCHER>(.*?)</VOUCHER>', xml_content, re.DOTALL)
    if voucher_match:
        voucher_xml = voucher_match.group(1)
        
        # Extract header fields
        guid = re.search(r'<GUID>(.*?)</GUID>', voucher_xml)
        date = re.search(r'<DATE>(.*?)</DATE>', voucher_xml)
        vtype = re.search(r'<VOUCHERTYPENAME>(.*?)</VOUCHERTYPENAME>', voucher_xml)
        vnum = re.search(r'<VOUCHERNUMBER>(.*?)</VOUCHERNUMBER>', voucher_xml)
        party = re.search(r'<PARTYLEDGERNAME>(.*?)</PARTYLEDGERNAME>', voucher_xml)
        narr = re.search(r'<NARRATION>(.*?)</NARRATION>', voucher_xml)
        
        print("\nVoucher Header:")
        if guid: print(f"  GUID: {guid.group(1)}")
        if date: print(f"  Date: {date.group(1)}")
        if vtype: print(f"  Type: {vtype.group(1)}")
        if vnum: print(f"  Number: {vnum.group(1)}")
        if party: print(f"  Party: {party.group(1)}")
        if narr: print(f"  Narration: {narr.group(1)[:50]}...")
        
        # Extract ledger entries
        print("\n  Ledger Entries:")
        ledger_entries = re.findall(r'<ALLLEDGERENTRIES\.LIST>(.*?)</ALLLEDGERENTRIES\.LIST>', voucher_xml, re.DOTALL)
        
        if ledger_entries:
            print(f"  Found {len(ledger_entries)} ledger entries")
            
            for i, entry in enumerate(ledger_entries[:5], 1):
                ledger = re.search(r'<LEDGERNAME>(.*?)</LEDGERNAME>', entry)
                amount = re.search(r'<AMOUNT>(.*?)</AMOUNT>', entry)
                
                if ledger and amount:
                    amt_val = amount.group(1).strip()
                    amt_float = float(amt_val) if amt_val else 0
                    dr_cr = "Dr" if amt_float < 0 else "Cr"
                    
                    print(f"    {i}. {ledger.group(1):30} {dr_cr:3} {abs(amt_float):12,.2f}")
        else:
            print("  No ledger entries found")
    
    # Summary
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    
    print("\nKey Findings:")
    print(f"1. Total Vouchers: {voucher_count}")
    print(f"2. XML Tags Found: {len(all_tags)}")
    print(f"3. Ledger Entries: {'Found' if ledger_entries else 'Not Found'}")
    
    if ledger_entries:
        print("\n✅ SUCCESS: Ledger entries are available!")
        print("\nNext Steps:")
        print("1. Update TDL generator with this structure")
        print("2. Update parser to extract ledger entries")
        print("3. Update sync service to insert entries")
        print("4. Update UI to display transaction view")
    else:
        print("\n❌ ISSUE: Ledger entries not found in response")
        print("Need to adjust TDL structure")
    
except requests.exceptions.ConnectionError:
    print("\nERROR: Cannot connect to Tally!")
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
