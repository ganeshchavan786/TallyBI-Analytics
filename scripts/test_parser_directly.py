"""
Test updated parser directly with XML response
"""
import sys
sys.path.insert(0, 'D:\\Project\\Katara Dental\\TDL\\Pramit\\TallyBI')

from app.core.tally_parser import TallyParser
import requests

TALLY_URL = "http://localhost:9000"

# Simple XML request for 5 fields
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
print("Testing Updated Parser with XML Response")
print("=" * 80)

# Get XML response from Tally
print("\nStep 1: Getting XML response from Tally...")
response = requests.post(
    TALLY_URL,
    data=tdl_request.encode('utf-8'),
    headers={'Content-Type': 'application/xml'},
    timeout=30
)

xml_response = response.text
print(f"Response size: {len(xml_response)} bytes")

# Test parser
print("\nStep 2: Testing parser...")
field_mapping = {
    'FLDGUID': 'guid',
    'FLDNAME': 'name',
    'FLDPARENT': 'parent',
    'FLDEMAIL': 'email',
    'FLDMOBILE': 'mobile'
}

ledgers = TallyParser.parse_xml_response(xml_response, field_mapping)

print(f"\nParser Result: {len(ledgers)} ledgers parsed")
print(f"Expected: 3,812 ledgers")

if len(ledgers) == 3812:
    print("\nSUCCESS: Parser works correctly!")
elif len(ledgers) == 619:
    print("\nFAILURE: Parser still using old line-by-line logic")
else:
    print(f"\nUNEXPECTED: Got {len(ledgers)} ledgers")

# Show first 5
print("\nFirst 5 ledgers:")
for i, ledger in enumerate(ledgers[:5], 1):
    print(f"{i}. {ledger.get('name')} - {ledger.get('mobile', 'No mobile')}")

print("\n" + "=" * 80)
