"""
Test Parser with POC Response
Purpose: Debug why parser is not extracting inventory/bill/bank entries
"""
import sys
sys.path.insert(0, '.')

from app.core.voucher_parser import VoucherParser

# Load POC response (which has the data)
print("=" * 80)
print("TESTING PARSER WITH POC RESPONSE")
print("=" * 80)

poc_file = "logs/poc_priority1_20260106_155256.xml"

with open(poc_file, 'r', encoding='utf-8') as f:
    xml_content = f.read()

print(f"\nLoaded POC response: {len(xml_content)} chars")

# Parse
print("\nParsing...")
vouchers, ledger_entries, inventory_entries, bill_entries, bank_entries = VoucherParser.parse_vouchers_with_entries(xml_content)

print("\n" + "=" * 80)
print("PARSING RESULTS")
print("=" * 80)
print(f"Vouchers: {len(vouchers)}")
print(f"Ledger entries: {len(ledger_entries)}")
print(f"Inventory entries: {len(inventory_entries)}")
print(f"Bill entries: {len(bill_entries)}")
print(f"Bank entries: {len(bank_entries)}")

# Show samples
if inventory_entries:
    print("\n" + "=" * 80)
    print("SAMPLE INVENTORY ENTRY")
    print("=" * 80)
    print(inventory_entries[0])
else:
    print("\n❌ NO INVENTORY ENTRIES EXTRACTED!")
    print("Checking XML for ALLINVENTORYENTRIES.LIST tags...")
    import re
    matches = re.findall(r'<ALLINVENTORYENTRIES\.LIST>.*?</ALLINVENTORYENTRIES\.LIST>', xml_content, re.DOTALL)
    print(f"Found {len(matches)} ALLINVENTORYENTRIES.LIST blocks in XML")
    if matches:
        print("\nFirst block sample (500 chars):")
        print(matches[0][:500])

if bill_entries:
    print("\n" + "=" * 80)
    print("SAMPLE BILL ENTRY")
    print("=" * 80)
    print(bill_entries[0])
else:
    print("\n❌ NO BILL ENTRIES EXTRACTED!")
    print("Checking XML for BILLALLOCATIONS.LIST tags...")
    import re
    matches = re.findall(r'<BILLALLOCATIONS\.LIST>.*?</BILLALLOCATIONS\.LIST>', xml_content, re.DOTALL)
    print(f"Found {len(matches)} BILLALLOCATIONS.LIST blocks in XML")
    if matches:
        print("\nFirst block sample (500 chars):")
        print(matches[0][:500])

if bank_entries:
    print("\n" + "=" * 80)
    print("SAMPLE BANK ENTRY")
    print("=" * 80)
    print(bank_entries[0])
else:
    print("\n❌ NO BANK ENTRIES EXTRACTED!")
    print("Checking XML for BANKALLOCATIONS.LIST tags...")
    import re
    matches = re.findall(r'<BANKALLOCATIONS\.LIST>.*?</BANKALLOCATIONS\.LIST>', xml_content, re.DOTALL)
    print(f"Found {len(matches)} BANKALLOCATIONS.LIST blocks in XML")
    if matches:
        print("\nFirst block sample (500 chars):")
        print(matches[0][:500])

print("\n" + "=" * 80)
print("CONCLUSION")
print("=" * 80)
if inventory_entries and bill_entries and bank_entries:
    print("✅ Parser is working correctly!")
    print("Issue must be in TDL or Tally response")
else:
    print("❌ Parser has issues extracting entries")
    print("Need to fix parser regex patterns")
