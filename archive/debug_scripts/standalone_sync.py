"""
Standalone Sync Script - Bypasses server, uses updated code directly
"""
import sys
import sqlite3
import requests
from datetime import datetime

# Import updated modules
from app.core.tdl_generator import TDLGenerator
from app.core.tally_parser import TallyParser

print("=" * 80)
print("STANDALONE SYNC - Using Updated Code Directly")
print("=" * 80)

# Step 1: Generate TDL
print("\nStep 1: Generating TDL...")
tdl_gen = TDLGenerator()
xml = tdl_gen.generate_ledger_xml()
print(f"Generated: {len(xml)} chars")

# Check format
if '$$SysName:XML' in xml:
    print("TDL Format: XML (CORRECT)")
elif '$$SysName:CSV' in xml:
    print("TDL Format: CSV (WRONG!)")
    sys.exit(1)

# Step 2: Get response from Tally
print("\nStep 2: Fetching from Tally...")
try:
    response = requests.post(
        "http://localhost:9000",
        data=xml.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=60
    ).text
    print(f"Response: {len(response)} chars ({len(response)/1024:.2f} KB)")
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)

# Count tags
fldname_count = response.count('<FLDNAME>')
print(f"<FLDNAME> tags: {fldname_count}")

# Step 3: Parse
print("\nStep 3: Parsing...")
ledgers = TallyParser.parse_ledgers(response)
print(f"Parsed: {len(ledgers)} ledgers")

if len(ledgers) != fldname_count:
    print(f"ERROR: Expected {fldname_count}, got {len(ledgers)}")
    sys.exit(1)

print("Parser SUCCESS!")

# Step 4: Database insert
print("\nStep 4: Inserting into database...")
conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Clear existing
cursor.execute('DELETE FROM mst_ledger')
print(f"Cleared existing records")

# Insert all
inserted = 0
for ledger in ledgers:
    try:
        cursor.execute("""
            INSERT INTO mst_ledger (
                guid, name, parent, alias, description, notes,
                is_revenue, is_deemedpositive, opening_balance, closing_balance,
                mailing_name, mailing_address, mailing_state, mailing_country, mailing_pincode,
                email, mobile, it_pan, gstn,
                gst_registration_type, gst_supply_type, gst_duty_head, tax_rate,
                bank_account_holder, bank_account_number, bank_ifsc, bank_swift,
                bank_name, bank_branch, bill_credit_period
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ledger.get('guid'),
            ledger.get('name'),
            ledger.get('parent') or '',
            ledger.get('alias') or '',
            ledger.get('description') or '',
            ledger.get('notes') or '',
            ledger.get('is_revenue'),
            ledger.get('is_deemedpositive'),
            ledger.get('opening_balance', 0),
            ledger.get('closing_balance', 0),
            ledger.get('mailing_name') or '',
            ledger.get('mailing_address') or '',
            ledger.get('mailing_state') or '',
            ledger.get('mailing_country') or '',
            ledger.get('mailing_pincode') or '',
            ledger.get('email') or '',
            ledger.get('mobile') or '',
            ledger.get('it_pan') or '',
            ledger.get('gstn') or '',
            ledger.get('gst_registration_type') or '',
            ledger.get('gst_supply_type') or '',
            ledger.get('gst_duty_head') or '',
            ledger.get('tax_rate', 0),
            ledger.get('bank_account_holder') or '',
            ledger.get('bank_account_number') or '',
            ledger.get('bank_ifsc') or '',
            ledger.get('bank_swift') or '',
            ledger.get('bank_name') or '',
            ledger.get('bank_branch') or '',
            ledger.get('bill_credit_period', 0)
        ))
        inserted += 1
        if inserted % 500 == 0:
            print(f"Inserted {inserted}...")
    except Exception as e:
        print(f"Error inserting {ledger.get('name')}: {e}")

conn.commit()
print(f"\nCommitted to database")

# Verify
cursor.execute('SELECT COUNT(*) FROM mst_ledger')
final_count = cursor.fetchone()[0]
conn.close()

print("\n" + "=" * 80)
print("SYNC COMPLETED")
print("=" * 80)
print(f"Inserted: {inserted}")
print(f"Verified in DB: {final_count}")

if final_count == fldname_count:
    print("\nSUCCESS: All ledgers synced!")
else:
    print(f"\nWARNING: Expected {fldname_count}, got {final_count}")

print("=" * 80)
