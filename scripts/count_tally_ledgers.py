"""
Direct test: Count how many ledgers Tally returns
"""
import requests
import re

TALLY_URL = "http://localhost:9000"

# Simple TDL to get all ledgers with just GUID and Name
tdl_request = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>LedgerReport</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:CSV</SVEXPORTFORMAT>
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
                        <FIELDS>FldGuid,FldName</FIELDS>
                    </LINE>
                    <FIELD NAME="FldGuid">
                        <SET>$Guid</SET>
                    </FIELD>
                    <FIELD NAME="FldName">
                        <SET>$Name</SET>
                    </FIELD>
                    <COLLECTION NAME="Ledger">
                        <TYPE>Ledger</TYPE>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

print("=" * 80)
print("Counting Ledgers from Tally")
print("=" * 80)

try:
    print("\nSending request to Tally...")
    response = requests.post(
        TALLY_URL,
        data=tdl_request.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=30
    )
    
    response_text = response.text
    print(f"Response size: {len(response_text)} bytes")
    
    # Count ledgers by counting FLDNAME tags
    ledger_count = response_text.count('<FLDNAME>')
    print(f"\nTotal ledgers in Tally response: {ledger_count}")
    
    # Extract names
    names = re.findall(r'<FLDNAME>(.*?)</FLDNAME>', response_text)
    print(f"Ledger names extracted: {len(names)}")
    
    print("\nFirst 10 ledgers:")
    for i, name in enumerate(names[:10], 1):
        print(f"{i}. {name}")
    
    print("\nLast 10 ledgers:")
    for i, name in enumerate(names[-10:], len(names)-9):
        print(f"{i}. {name}")
    
    # Save response
    with open('scripts/tally_count_response.txt', 'w', encoding='utf-8') as f:
        f.write(response_text)
    
    print(f"\n{'=' * 80}")
    print(f"RESULT: Tally returned {ledger_count} ledgers")
    print(f"Expected: 3,812 ledgers")
    print(f"Match: {'YES' if ledger_count == 3812 else 'NO'}")
    print("=" * 80)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
