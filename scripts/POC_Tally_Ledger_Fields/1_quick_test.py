"""
Quick Test: Fetch 5 ledgers with specific fields
"""
import requests
from datetime import datetime

TALLY_URL = "http://localhost:9000"

# CSV format - much faster
tdl_request = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>LedgerTest</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:CSV</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="LedgerTest">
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
                        <FIELDS>FldName,FldParent,FldEmail,FldMobile,FldGSTN,FldPAN,FldBankName,FldBankAccount,FldAddress,FldState</FIELDS>
                    </LINE>
                    <FIELD NAME="FldName"><SET>$Name</SET></FIELD>
                    <FIELD NAME="FldParent"><SET>$Parent</SET></FIELD>
                    <FIELD NAME="FldEmail"><SET>$Email</SET></FIELD>
                    <FIELD NAME="FldMobile"><SET>$LedgerMobile</SET></FIELD>
                    <FIELD NAME="FldGSTN"><SET>$PartyGSTIN</SET></FIELD>
                    <FIELD NAME="FldPAN"><SET>$IncomeTaxNumber</SET></FIELD>
                    <FIELD NAME="FldBankName"><SET>$BankName</SET></FIELD>
                    <FIELD NAME="FldBankAccount"><SET>$BankAccountNumber</SET></FIELD>
                    <FIELD NAME="FldAddress"><SET>$Address</SET></FIELD>
                    <FIELD NAME="FldState"><SET>$LedgerStateName</SET></FIELD>
                    <COLLECTION NAME="Ledger">
                        <TYPE>Ledger</TYPE>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

try:
    print("Testing Tally Connection...")
    print("Fetching 10 ledgers with key fields")
    
    response = requests.post(
        TALLY_URL,
        data=tdl_request.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=10
    )
    
    if response.status_code == 200:
        print(f"\nSuccess! Response size: {len(response.text)} chars")
        
        # Save response
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"test_response_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        print(f"Saved: {filename}")
        
        # Show first 10 lines
        lines = response.text.split('\n')
        print(f"\nFirst 10 lines of response:")
        print("-" * 60)
        for i, line in enumerate(lines[:10], 1):
            print(f"{i}. {line[:80]}")
        
        print(f"\nTotal lines: {len(lines)}")
        print(f"\nCheck {filename} for full response")
        
    else:
        print(f"Error: {response.status_code}")
        
except requests.exceptions.Timeout:
    print("Timeout! Try increasing timeout or reducing data")
except requests.exceptions.ConnectionError:
    print("Connection Error! Check if Tally is running on port 9000")
except Exception as e:
    print(f"Error: {e}")
