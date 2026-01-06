"""
POC: Use Exact TDL Request from TallyBI Project
This uses the SAME request that TallyBI uses successfully
"""
import requests
from datetime import datetime

TALLY_URL = "http://localhost:9000"

# EXACT TDL from TallyBI - tdl_generator.py (Lines 29-93)
# This is the WORKING request that fetches 9 fields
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
                        <FIELDS>FldGuid,FldName,FldParent,FldOpeningBalance,FldAlias,FldDescription,FldNotes,FldIsRevenue,FldIsDeemedPositive</FIELDS>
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
                    <FIELD NAME="FldOpeningBalance">
                        <SET>$OpeningBalance</SET>
                    </FIELD>
                    <FIELD NAME="FldAlias">
                        <SET>$OnlyAlias</SET>
                    </FIELD>
                    <FIELD NAME="FldDescription">
                        <SET>$Description</SET>
                    </FIELD>
                    <FIELD NAME="FldNotes">
                        <SET>$Notes</SET>
                    </FIELD>
                    <FIELD NAME="FldIsRevenue">
                        <SET>$IsRevenue</SET>
                    </FIELD>
                    <FIELD NAME="FldIsDeemedPositive">
                        <SET>$IsDeemedPositive</SET>
                    </FIELD>
                    <COLLECTION NAME="Ledger">
                        <TYPE>Ledger</TYPE>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

print("=" * 70)
print("POC: Testing TallyBI's Exact TDL Request")
print("=" * 70)
print("\nThis is the SAME request TallyBI uses successfully")
print("Fetching: 9 fields (guid, name, parent, opening_balance, etc.)")
print("\nSending request to Tally...")

try:
    response = requests.post(
        TALLY_URL,
        data=tdl_request.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=30
    )
    
    if response.status_code == 200:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"tallybi_response_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        lines = response.text.split('\n')
        
        print(f"\nSuccess!")
        print(f"Response size: {len(response.text)} chars")
        print(f"Total lines: {len(lines)}")
        print(f"Saved: {filename}")
        
        print(f"\nFirst 15 lines:")
        print("-" * 70)
        for i, line in enumerate(lines[:15], 1):
            print(f"{i:3}. {line[:65]}")
        
        # Count fields
        field_count = 0
        for line in lines[:100]:
            if '<FLD' in line:
                field_count += 1
        
        print(f"\nFound ~{field_count} field tags in first 100 lines")
        print(f"\nNext: Check {filename} to see what fields Tally returns")
        
    else:
        print(f"\nError: {response.status_code}")
        print(response.text[:500])
        
except requests.exceptions.Timeout:
    print("\nTimeout! Response taking too long")
    print("This means Tally is processing the request")
    print("Try: Reduce data or check Tally performance")
    
except requests.exceptions.ConnectionError:
    print("\nConnection Error!")
    print("Check: Tally running on port 9000?")
    
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
