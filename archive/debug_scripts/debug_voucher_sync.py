"""
Debug Voucher Sync - Step by Step Testing
"""
import sys
import asyncio
from datetime import date

print("=" * 80)
print("DEBUG: Voucher Sync Process")
print("=" * 80)

# Step 1: Test TDL Generation
print("\n[Step 1] Testing TDL Generation...")
try:
    from app.core.tdl_generator import TDLGenerator
    
    generator = TDLGenerator()
    xml = generator.generate_voucher_xml('20250401', '20250410')
    
    print(f"✅ TDL Generated: {len(xml)} characters")
    print(f"\nFirst 500 chars:")
    print(xml[:500])
    
    # Check if it's Collection type
    if '<TYPE>Collection</TYPE>' in xml:
        print("✅ TDL Type: Collection (Correct)")
    else:
        print("❌ TDL Type: Not Collection (Wrong)")
    
    # Check if it fetches ledger entries
    if 'AllLedgerEntries' in xml:
        print("✅ Fetches: AllLedgerEntries (Correct)")
    else:
        print("❌ Missing: AllLedgerEntries (Wrong)")
        
except Exception as e:
    print(f"❌ TDL Generation Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 2: Test Tally Connection
print("\n[Step 2] Testing Tally Connection...")
try:
    import requests
    
    response = requests.post(
        "http://localhost:9000",
        data=xml.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=30
    )
    
    print(f"✅ Tally Response: {response.status_code}")
    print(f"✅ Response Size: {len(response.text)} chars ({len(response.text)/1024:.2f} KB)")
    
    # Save response for inspection
    with open('logs/debug_voucher_response.xml', 'w', encoding='utf-8') as f:
        f.write(response.text)
    print("✅ Response saved to: logs/debug_voucher_response.xml")
    
    tally_response = response.text
    
except requests.exceptions.ConnectionError:
    print("❌ Cannot connect to Tally on port 9000")
    print("   Please ensure Tally is running and company is loaded")
    sys.exit(1)
except Exception as e:
    print(f"❌ Tally Connection Failed: {e}")
    sys.exit(1)

# Step 3: Test Parser
print("\n[Step 3] Testing Parser...")
try:
    from app.core.voucher_parser import VoucherParser
    
    vouchers, entries = VoucherParser.parse_vouchers_with_entries(tally_response)
    
    print(f"✅ Parsed: {len(vouchers)} vouchers")
    print(f"✅ Parsed: {len(entries)} ledger entries")
    
    if vouchers:
        print(f"\nSample Voucher:")
        v = vouchers[0]
        print(f"  GUID: {v.get('guid')}")
        print(f"  Date: {v.get('date')}")
        print(f"  Type: {v.get('voucher_type')}")
        print(f"  Number: {v.get('voucher_number')}")
        print(f"  Party: {v.get('party_name')}")
        print(f"  Narration: {v.get('narration')[:50] if v.get('narration') else 'None'}...")
    
    if entries:
        print(f"\nSample Ledger Entries (first 3):")
        for i, e in enumerate(entries[:3], 1):
            print(f"  {i}. Ledger: {e.get('ledger'):30} Amount: {e.get('amount'):12,.2f}")
    
    if not vouchers:
        print("❌ No vouchers parsed!")
        print("   Check parser logic or Tally response format")
        sys.exit(1)
    
    if not entries:
        print("⚠️  No ledger entries parsed!")
        print("   Vouchers may not have ledger entries in response")
        
except Exception as e:
    print(f"❌ Parser Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Step 4: Test Database Insertion
print("\n[Step 4] Testing Database Insertion...")
try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import Session
    
    engine = create_engine('sqlite:///./tally.db')
    db = Session(engine)
    
    # Clear existing data
    print("Clearing existing data...")
    db.execute(text("DELETE FROM trn_accounting"))
    db.execute(text("DELETE FROM trn_voucher"))
    db.commit()
    print("✅ Cleared existing data")
    
    # Insert vouchers
    print(f"Inserting {len(vouchers)} vouchers...")
    inserted_v = 0
    for voucher in vouchers:
        try:
            db.execute(text("""
                INSERT INTO trn_voucher (
                    guid, date, voucher_type, voucher_number,
                    reference_number, reference_date, narration, 
                    party_name, place_of_supply,
                    is_invoice, is_accounting_voucher, 
                    is_inventory_voucher, is_order_voucher
                )
                VALUES (
                    :guid, :date, :voucher_type, :voucher_number,
                    :reference_number, :reference_date, :narration,
                    :party_name, :place_of_supply,
                    :is_invoice, :is_accounting_voucher,
                    :is_inventory_voucher, :is_order_voucher
                )
            """), {
                'guid': voucher.get('guid'),
                'date': voucher.get('date'),
                'voucher_type': voucher.get('voucher_type'),
                'voucher_number': voucher.get('voucher_number'),
                'reference_number': voucher.get('reference_number') or '',
                'reference_date': voucher.get('reference_date') or None,
                'narration': voucher.get('narration') or '',
                'party_name': voucher.get('party_name') or '',
                'place_of_supply': voucher.get('place_of_supply') or '',
                'is_invoice': voucher.get('is_invoice'),
                'is_accounting_voucher': voucher.get('is_accounting_voucher'),
                'is_inventory_voucher': voucher.get('is_inventory_voucher'),
                'is_order_voucher': voucher.get('is_order_voucher')
            })
            inserted_v += 1
        except Exception as e:
            print(f"  Error inserting voucher {voucher.get('voucher_number')}: {e}")
    
    print(f"✅ Inserted {inserted_v} vouchers")
    
    # Insert entries
    print(f"Inserting {len(entries)} ledger entries...")
    inserted_e = 0
    for entry in entries:
        try:
            db.execute(text("""
                INSERT INTO trn_accounting (
                    guid, ledger, amount, amount_forex, currency
                )
                VALUES (
                    :guid, :ledger, :amount, :amount_forex, :currency
                )
            """), {
                'guid': entry.get('guid'),
                'ledger': entry.get('ledger'),
                'amount': entry.get('amount', 0),
                'amount_forex': entry.get('amount_forex', 0),
                'currency': entry.get('currency') or ''
            })
            inserted_e += 1
        except Exception as e:
            print(f"  Error inserting entry for {entry.get('ledger')}: {e}")
    
    print(f"✅ Inserted {inserted_e} ledger entries")
    
    # Commit
    db.commit()
    print("✅ Committed to database")
    
    # Verify
    v_count = db.execute(text("SELECT COUNT(*) FROM trn_voucher")).scalar()
    e_count = db.execute(text("SELECT COUNT(*) FROM trn_accounting")).scalar()
    
    print(f"\n✅ VERIFICATION:")
    print(f"   trn_voucher: {v_count} records")
    print(f"   trn_accounting: {e_count} records")
    
    db.close()
    
except Exception as e:
    print(f"❌ Database Insertion Failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)
print("✅ DEBUG COMPLETE - All steps passed!")
print("=" * 80)
print("\nNext: Run check_voucher_tables.py to verify data")
