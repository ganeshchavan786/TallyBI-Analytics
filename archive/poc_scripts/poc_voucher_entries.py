"""
POC: Test Tally Voucher with Ledger Entries
Purpose: Understand voucher structure with ledger entries before full implementation
"""
import requests
import re
from datetime import datetime

print("=" * 80)
print("POC: Testing Tally Voucher with Ledger Entries")
print("=" * 80)

# TDL to get ONE voucher with its ledger entries
tdl_xml = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>VoucherExport</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
                <SVFROMDATE TYPE="Date">1-Apr-2025</SVFROMDATE>
                <SVTODATE TYPE="Date">31-Mar-2026</SVTODATE>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="VoucherExport">
                        <FORMS>VoucherForm</FORMS>
                    </REPORT>
                    <FORM NAME="VoucherForm">
                        <PARTS>VoucherPart</PARTS>
                    </FORM>
                    <PART NAME="VoucherPart">
                        <LINES>VoucherLine</LINES>
                        <REPEAT>VoucherLine : Voucher</REPEAT>
                        <SCROLLED>Vertical</SCROLLED>
                    </PART>
                    <LINE NAME="VoucherLine">
                        <FIELDS>FldGuid,FldDate,FldType,FldNumber,FldParty,FldNarration</FIELDS>
                        <EXPLODE>LedgerEntries</EXPLODE>
                    </LINE>
                    <FIELD NAME="FldGuid">
                        <SET>$Guid</SET>
                    </FIELD>
                    <FIELD NAME="FldDate">
                        <SET>$Date</SET>
                    </FIELD>
                    <FIELD NAME="FldType">
                        <SET>$VoucherTypeName</SET>
                    </FIELD>
                    <FIELD NAME="FldNumber">
                        <SET>$VoucherNumber</SET>
                    </FIELD>
                    <FIELD NAME="FldParty">
                        <SET>$PartyLedgerName</SET>
                    </FIELD>
                    <FIELD NAME="FldNarration">
                        <SET>$Narration</SET>
                    </FIELD>
                    
                    <PART NAME="LedgerEntries">
                        <LINES>LedgerLine</LINES>
                        <REPEAT>LedgerLine : AllLedgerEntries</REPEAT>
                        <SCROLLED>Vertical</SCROLLED>
                    </PART>
                    <LINE NAME="LedgerLine">
                        <FIELDS>FldLedger,FldAmount,FldAmountDr,FldAmountCr</FIELDS>
                    </LINE>
                    <FIELD NAME="FldLedger">
                        <SET>$LedgerName</SET>
                    </FIELD>
                    <FIELD NAME="FldAmount">
                        <SET>$Amount</SET>
                    </FIELD>
                    <FIELD NAME="FldAmountDr">
                        <SET>if $$IsDr:$Amount then $Amount else 0</SET>
                    </FIELD>
                    <FIELD NAME="FldAmountCr">
                        <SET>if $$IsCr:$Amount then $Amount else 0</SET>
                    </FIELD>
                    
                    <COLLECTION NAME="Voucher">
                        <TYPE>Voucher</TYPE>
                        <FETCH>Guid, Date, VoucherTypeName, VoucherNumber, PartyLedgerName, Narration</FETCH>
                        <FILTER>NotCancelled</FILTER>
                    </COLLECTION>
                    <COLLECTION NAME="AllLedgerEntries">
                        <TYPE>AllLedgerEntries</TYPE>
                        <FETCH>LedgerName, Amount</FETCH>
                    </COLLECTION>
                    <SYSTEM TYPE="Formulae" NAME="NotCancelled">NOT $IsCancelled AND NOT $IsOptional</SYSTEM>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

print(f"\n[Step 1] Sending request to Tally...")
print(f"TDL Size: {len(tdl_xml)} characters")

try:
    response = requests.post(
        "http://localhost:9000",
        data=tdl_xml.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=60
    )
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Size: {len(response.text)} characters")
    
    # Save response
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"logs/poc_voucher_entries_{timestamp}.xml"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(response.text)
    
    print(f"Response saved to: {filename}")
    
    # Analyze structure
    print("\n[Step 2] Analyzing Response Structure...")
    
    xml_content = response.text
    
    # Find all field tags
    field_tags = set(re.findall(r'<(FLD[A-Z]+)>', xml_content))
    
    print(f"\nFields Found: {len(field_tags)}")
    for tag in sorted(field_tags):
        count = xml_content.count(f'<{tag}>')
        print(f"  - {tag:20} : {count} occurrences")
    
    # Extract first voucher as sample
    print("\n[Step 3] Sample Voucher Structure...")
    
    # Find first voucher
    voucher_match = re.search(r'<FLDGUID>(.*?)</FLDGUID>', xml_content)
    if voucher_match:
        print(f"\nVoucher GUID: {voucher_match.group(1)}")
    
    # Find voucher header fields
    for field in ['FLDDATE', 'FLDTYPE', 'FLDNUMBER', 'FLDPARTY', 'FLDNARRATION']:
        match = re.search(f'<{field}>(.*?)</{field}>', xml_content)
        if match:
            value = match.group(1).strip()
            print(f"{field}: {value if value else '(empty)'}")
    
    # Find ledger entries for first voucher
    print("\n[Step 4] Ledger Entries Structure...")
    
    # Count ledger entries
    ledger_count = xml_content.count('<FLDLEDGER>')
    print(f"\nTotal Ledger Entries: {ledger_count}")
    
    # Extract first few ledger entries
    ledger_pattern = r'<FLDLEDGER>(.*?)</FLDLEDGER>.*?<FLDAMOUNT>(.*?)</FLDAMOUNT>.*?<FLDAMOUNTDR>(.*?)</FLDAMOUNTDR>.*?<FLDAMOUNTCR>(.*?)</FLDAMOUNTCR>'
    ledger_matches = re.findall(ledger_pattern, xml_content, re.DOTALL)
    
    if ledger_matches:
        print("\nSample Ledger Entries (first 5):")
        for i, (ledger, amount, dr, cr) in enumerate(ledger_matches[:5], 1):
            print(f"\n  Entry {i}:")
            print(f"    Ledger: {ledger.strip()}")
            print(f"    Amount: {amount.strip()}")
            print(f"    Debit:  {dr.strip()}")
            print(f"    Credit: {cr.strip()}")
    
    # Recommendations
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    
    print("\nKey Findings:")
    print(f"1. Total Fields: {len(field_tags)}")
    print(f"2. Ledger Entries: {ledger_count}")
    print(f"3. Response Format: XML")
    
    print("\nNext Steps:")
    print("1. Update TDL to fetch voucher + ledger entries")
    print("2. Update parser to handle nested structure")
    print("3. Update sync to insert both voucher and entries")
    print("4. Update UI to display transaction view")
    
    print("\nReady to proceed with full implementation!")
    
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
