"""
Test Tally response to see how many ledgers are returned
"""
import sys
import re
sys.path.append('..')

from app.services.tally_client import TallyClient
from app.core.tdl_generator import TDLGenerator

print("=" * 80)
print("Testing Tally Ledger Response")
print("=" * 80)

# Generate TDL request
tdl_gen = TDLGenerator()
xml_request = tdl_gen.generate_ledger_xml()

print("\nStep 1: Sending request to Tally...")
print(f"Request size: {len(xml_request)} bytes")

# Send to Tally
client = TallyClient()
try:
    response = client.post_xml(xml_request)
    print(f"Response size: {len(response)} bytes")
    
    # Count ENVELOPE tags (each ledger is in ENVELOPE)
    envelope_count = response.count('<ENVELOPE>')
    print(f"\nTotal <ENVELOPE> tags found: {envelope_count}")
    
    # Count FLDNAME tags (each ledger has FLDNAME)
    fldname_count = response.count('<FLDNAME>')
    print(f"Total <FLDNAME> tags found: {fldname_count}")
    
    # Extract first 10 ledger names
    names = re.findall(r'<FLDNAME>(.*?)</FLDNAME>', response)
    print(f"\nTotal ledger names extracted: {len(names)}")
    
    if names:
        print("\nFirst 10 ledgers:")
        for i, name in enumerate(names[:10], 1):
            print(f"{i}. {name}")
    
    # Save response for analysis
    with open('scripts/tally_full_response.txt', 'w', encoding='utf-8') as f:
        f.write(response)
    print(f"\nFull response saved to: scripts/tally_full_response.txt")
    
    print("\n" + "=" * 80)
    print(f"RESULT: Tally returned {len(names)} ledgers")
    print("=" * 80)
    
except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
