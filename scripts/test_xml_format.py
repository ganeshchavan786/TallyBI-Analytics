"""
Test XML format with all 30 fields - Direct Tally test
"""
import requests
import re

TALLY_URL = "http://localhost:9000"

# XML format TDL with all 30 fields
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
                        <FIELDS>FldGuid,FldName,FldParent,FldEmail,FldMobile</FIELDS>
                    </LINE>
                    <FIELD NAME="FldGuid">
                        <SET>$Guid</SET>
                    </FIELD>
                    <FIELD NAME="FldName">
                        <SET>$Name</SET>
                    </FIELD>
                    <FIELD NAME="FldParent">
                        <SET>if $$IsEqual:$Parent:$$SysName:Primary then "" else $Parent</SET>
                    </FIELD>
                    <FIELD NAME="FldEmail">
                        <SET>$Email</SET>
                    </FIELD>
                    <FIELD NAME="FldMobile">
                        <SET>$LedgerMobile</SET>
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
print("Testing XML Format with Tally")
print("=" * 80)

try:
    print("\nSending XML format request to Tally...")
    response = requests.post(
        TALLY_URL,
        data=tdl_request.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=60
    )
    
    response_text = response.text
    print(f"Response size: {len(response_text)} bytes")
    
    # Count ENVELOPE tags
    envelope_count = response_text.count('<ENVELOPE>')
    print(f"Total <ENVELOPE> tags: {envelope_count}")
    
    # Count FLDNAME tags
    fldname_count = response_text.count('<FLDNAME>')
    print(f"Total <FLDNAME> tags: {fldname_count}")
    
    # Extract names
    names = re.findall(r'<FLDNAME>(.*?)</FLDNAME>', response_text)
    print(f"Total ledger names extracted: {len(names)}")
    
    print("\nFirst 10 ledgers:")
    for i, name in enumerate(names[:10], 1):
        print(f"{i}. {name}")
    
    # Save response
    with open('scripts/xml_format_response.txt', 'w', encoding='utf-8') as f:
        f.write(response_text)
    
    print(f"\n{'=' * 80}")
    print(f"RESULT: XML format returned {len(names)} ledgers")
    print(f"Expected: 3,812 ledgers")
    if len(names) == 3812:
        print("SUCCESS: XML format works perfectly!")
    else:
        print(f"ISSUE: Only {len(names)} ledgers returned")
    print("=" * 80)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
