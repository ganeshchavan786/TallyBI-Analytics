"""
Test parser directly on latest response file
"""
import sys
sys.path.insert(0, 'D:\\Project\\Katara Dental\\TDL\\Pramit\\TallyBI')

from app.core.tally_parser import TallyParser
import glob
import os

# Get latest response file
response_files = glob.glob('logs/tally_response_*.xml')
latest_file = max(response_files, key=os.path.getctime)

print("=" * 80)
print("PARSER TEST ON LATEST RESPONSE FILE")
print("=" * 80)
print(f"\nFile: {latest_file}")

# Read response
with open(latest_file, 'r', encoding='utf-8') as f:
    response = f.read()

print(f"Response size: {len(response)} chars")

# Count tags in response
fldname_count = response.count('<FLDNAME>')
print(f"<FLDNAME> tags in response: {fldname_count}")

# Test parser
print("\nTesting parser...")
ledgers = TallyParser.parse_ledgers(response)
print(f"Parser extracted: {len(ledgers)} ledgers")

if len(ledgers) == fldname_count:
    print("\nSUCCESS: Parser extracted all ledgers!")
else:
    print(f"\nFAILURE: Expected {fldname_count}, got {len(ledgers)}")
    print(f"Missing: {fldname_count - len(ledgers)} ledgers")

# Show first and last
if ledgers:
    print(f"\nFirst ledger: {ledgers[0].get('name')}")
    print(f"Last ledger: {ledgers[-1].get('name')}")

print("=" * 80)
