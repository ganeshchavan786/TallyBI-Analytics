"""
POC: Test Tally Voucher Request/Response
Purpose: Understand what fields Tally returns for vouchers before coding
"""
import requests
import re
from datetime import datetime

print("=" * 80)
print("POC: Testing Tally Voucher Request/Response")
print("=" * 80)

# Step 1: Generate TDL Request (Simple version to see what Tally returns)
print("\n[Step 1] Generating TDL Request...")

# Simple TDL to get voucher data
tdl_xml = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>VoucherReport</ID>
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
                    <REPORT NAME="VoucherReport">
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
                        <FIELDS>FldGuid,FldDate,FldVoucherType,FldVoucherNumber,FldReferenceNumber,FldReferenceDate,FldNarration,FldPartyName,FldPlaceOfSupply</FIELDS>
                    </LINE>
                    <FIELD NAME="FldGuid">
                        <SET>$Guid</SET>
                    </FIELD>
                    <FIELD NAME="FldDate">
                        <SET>$Date</SET>
                    </FIELD>
                    <FIELD NAME="FldVoucherType">
                        <SET>$VoucherTypeName</SET>
                    </FIELD>
                    <FIELD NAME="FldVoucherNumber">
                        <SET>$VoucherNumber</SET>
                    </FIELD>
                    <FIELD NAME="FldReferenceNumber">
                        <SET>$Reference</SET>
                    </FIELD>
                    <FIELD NAME="FldReferenceDate">
                        <SET>$ReferenceDate</SET>
                    </FIELD>
                    <FIELD NAME="FldNarration">
                        <SET>$Narration</SET>
                    </FIELD>
                    <FIELD NAME="FldPartyName">
                        <SET>$PartyLedgerName</SET>
                    </FIELD>
                    <FIELD NAME="FldPlaceOfSupply">
                        <SET>$PlaceOfSupply</SET>
                    </FIELD>
                    <COLLECTION NAME="Voucher">
                        <TYPE>Voucher</TYPE>
                        <FETCH>Guid, Date, VoucherTypeName, VoucherNumber, Reference, ReferenceDate, Narration, PartyLedgerName, PlaceOfSupply</FETCH>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

print(f"TDL Request Size: {len(tdl_xml)} characters")
print(f"Export Format: XML")
print(f"Date Range: 1-Apr-2025 to 31-Mar-2026")

# Step 2: Send Request to Tally
print("\n[Step 2] Sending Request to Tally...")
print("Tally Server: localhost:9000")

try:
    response = requests.post(
        "http://localhost:9000",
        data=tdl_xml.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=60
    )
    
    print(f"Response Status: {response.status_code}")
    print(f"Response Size: {len(response.text)} characters ({len(response.text)/1024:.2f} KB)")
    
    # Step 3: Analyze Response
    print("\n[Step 3] Analyzing Response...")
    
    # Count XML tags to identify fields
    xml_content = response.text
    
    # Find all unique field tags
    field_tags = set(re.findall(r'<(FLD[A-Z]+)>', xml_content))
    
    print(f"\nFields Found in Response: {len(field_tags)}")
    print("\nField List:")
    for i, tag in enumerate(sorted(field_tags), 1):
        # Count occurrences
        count = xml_content.count(f'<{tag}>')
        print(f"  {i}. {tag:30} - {count} occurrences")
    
    # Step 4: Extract Sample Data
    print("\n[Step 4] Extracting Sample Vouchers...")
    
    # Count total vouchers
    voucher_count = xml_content.count('<FLDGUID>')
    print(f"\nTotal Vouchers in Response: {voucher_count}")
    
    # Extract first 3 vouchers as samples
    print("\nSample Vouchers:")
    
    for field in sorted(field_tags):
        pattern = f'<{field}>(.*?)</{field}>'
        matches = re.findall(pattern, xml_content, re.DOTALL)
        
        if matches and field == 'FLDGUID':
            print(f"\n--- Sample 1 ---")
        
        if matches:
            # Show first 3 samples
            for i in range(min(3, len(matches))):
                value = matches[i].strip()
                if len(value) > 100:
                    value = value[:100] + "..."
                
                if i == 0:
                    print(f"{field}: {value}")
    
    # Step 5: Save Response for Analysis
    print("\n[Step 5] Saving Response...")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"logs/poc_voucher_response_{timestamp}.xml"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(xml_content)
    
    print(f"Response saved to: {filename}")
    
    # Step 6: Recommendations
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)
    
    print("\nRecommendations:")
    print(f"1. Total Fields Available: {len(field_tags)}")
    print(f"2. Total Vouchers: {voucher_count}")
    print(f"3. Response Format: XML (Good!)")
    print(f"4. Response Size: {len(xml_content)/1024:.2f} KB")
    
    print("\nNext Steps:")
    print("1. Review saved response file to see actual data")
    print("2. Identify which fields are needed (compare with database)")
    print("3. Update TDL to request all needed fields")
    print("4. Update parser to handle all fields")
    print("5. Test with updated code")
    
    print("\nDatabase Fields (13):")
    db_fields = [
        'guid', 'date', 'voucher_type', 'voucher_number',
        'reference_number', 'reference_date', 'narration',
        'party_name', 'place_of_supply', 'is_invoice',
        'is_accounting_voucher', 'is_inventory_voucher', 'is_order_voucher'
    ]
    for i, field in enumerate(db_fields, 1):
        print(f"  {i}. {field}")
    
    print("\nCompare Tally fields with Database fields to ensure all are requested!")
    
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
