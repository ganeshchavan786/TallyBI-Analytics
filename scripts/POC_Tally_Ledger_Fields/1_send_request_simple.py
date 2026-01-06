"""
POC: Send Simple Request to Tally - Fetch Only 1 Ledger
"""
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

TALLY_URL = "http://localhost:9000"

# Simple request - fetch ONLY first ledger with ALL fields
tdl_request = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Object</TYPE>
        <ID>LedgerSingle</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="LedgerSingle">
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
                        <EXPLODE>Yes</EXPLODE>
                    </LINE>
                    <COLLECTION NAME="Ledger">
                        <TYPE>Ledger</TYPE>
                        <FETCH>*, Name, Parent, Address.List, BankDetails.List, MailingName.List</FETCH>
                        <NATIVEMETHOD>*</NATIVEMETHOD>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

def send_request():
    try:
        print("=" * 60)
        print("POC: Tally Ledger Fields - Simple Request")
        print("=" * 60)
        print(f"\nSending request to {TALLY_URL}")
        print("Fetching: First ledger with ALL fields")
        
        response = requests.post(
            TALLY_URL,
            data=tdl_request.encode('utf-8'),
            headers={'Content-Type': 'application/xml'},
            timeout=60
        )
        
        if response.status_code == 200:
            print(f"\nSuccess! Response size: {len(response.text)} chars")
            
            # Save response
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"response_{timestamp}.xml"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            print(f"Saved: {filename}")
            
            # Parse and show structure
            try:
                root = ET.fromstring(response.text)
                ledgers = root.findall('.//LEDGER')
                print(f"\nFound {len(ledgers)} ledger(s)")
                
                if ledgers:
                    first = ledgers[0]
                    elements = [child.tag for child in first]
                    
                    print(f"\nFirst ledger has {len(elements)} elements:")
                    for i, elem in enumerate(elements[:30], 1):
                        print(f"  {i}. {elem}")
                    
                    if len(elements) > 30:
                        print(f"  ... and {len(elements) - 30} more")
                    
                    # Save element list
                    with open(f"elements_{timestamp}.txt", 'w') as f:
                        for i, elem in enumerate(elements, 1):
                            f.write(f"{i}. {elem}\n")
                    
                    print(f"\nComplete list saved: elements_{timestamp}.txt")
                    print("\nNext: Run 3_analyze_fields.py")
                
            except Exception as e:
                print(f"Parse error: {e}")
        else:
            print(f"Error: {response.status_code}")
            print(response.text[:500])
            
    except requests.exceptions.Timeout:
        print("\nTimeout! Tally response too slow.")
        print("Try: Reduce ledger count or check Tally performance")
        
    except requests.exceptions.ConnectionError:
        print("\nConnection Error!")
        print("Check:")
        print("  1. Tally is running")
        print("  2. Port 9000 is correct")
        print("  3. Company is loaded")
        
    except Exception as e:
        print(f"\nError: {e}")

if __name__ == "__main__":
    send_request()
