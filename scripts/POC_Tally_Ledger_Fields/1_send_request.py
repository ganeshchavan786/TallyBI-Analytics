"""
POC: Send Request to Tally and Capture Response
Step 1: Send TDL request to Tally and save raw response
"""
import requests
import xml.etree.ElementTree as ET
from datetime import datetime

# Tally configuration
TALLY_URL = "http://localhost:9000"

# Simple TDL request for ONE ledger with ALL possible fields
tdl_request = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>LedgerExport</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="LedgerExport">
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
                        <FETCH>*</FETCH>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

def send_request():
    """Send request to Tally and capture response"""
    try:
        print("=" * 60)
        print("POC: Tally Ledger Fields Analysis")
        print("=" * 60)
        print(f"\nStep 1: Sending request to Tally at {TALLY_URL}")
        print("Request: Fetching ALL fields from Ledger master")
        
        # Send request
        response = requests.post(
            TALLY_URL,
            data=tdl_request.encode('utf-8'),
            headers={'Content-Type': 'application/xml'},
            timeout=30
        )
        
        if response.status_code == 200:
            print(f"\n✅ Success! Received response ({len(response.text)} chars)")
            
            # Save raw response
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"response_raw_{timestamp}.xml"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            print(f"✅ Raw response saved: {filename}")
            
            # Show first 1000 chars
            print("\nFirst 1000 characters of response:")
            print("-" * 60)
            print(response.text[:1000])
            print("-" * 60)
            
            # Try to parse and count ledgers
            try:
                root = ET.fromstring(response.text)
                ledgers = root.findall('.//LEDGER')
                print(f"\n✅ Found {len(ledgers)} ledger(s) in response")
                
                if ledgers:
                    print(f"\nAnalyzing first ledger structure...")
                    first_ledger = ledgers[0]
                    
                    # Get all child elements
                    all_elements = []
                    for child in first_ledger:
                        all_elements.append(child.tag)
                    
                    print(f"✅ First ledger has {len(all_elements)} direct child elements")
                    print("\nDirect child elements:")
                    for i, elem in enumerate(all_elements[:20], 1):
                        print(f"  {i}. {elem}")
                    
                    if len(all_elements) > 20:
                        print(f"  ... and {len(all_elements) - 20} more elements")
                    
                    # Save element list
                    with open(f"elements_list_{timestamp}.txt", 'w', encoding='utf-8') as f:
                        f.write("All Elements in First Ledger:\n")
                        f.write("=" * 60 + "\n")
                        for i, elem in enumerate(all_elements, 1):
                            f.write(f"{i}. {elem}\n")
                    
                    print(f"\n✅ Complete element list saved: elements_list_{timestamp}.txt")
                
            except Exception as e:
                print(f"⚠️ Could not parse XML: {e}")
            
            print("\n" + "=" * 60)
            print("Next Step: Run 3_analyze_fields.py to extract all fields")
            print("=" * 60)
            
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(f"Response: {response.text[:500]}")
            
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to Tally")
        print("Make sure:")
        print("  1. Tally is running")
        print("  2. Port 9000 is correct")
        print("  3. Company is loaded")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    send_request()
