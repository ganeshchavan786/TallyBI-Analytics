import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

print('=' * 80)
print('SAMPLE VOUCHER WITH LEDGER ENTRIES')
print('=' * 80)

# Get one voucher
cursor.execute("""
    SELECT guid, date, voucher_type, voucher_number, 
           party_name, narration
    FROM trn_voucher 
    LIMIT 1
""")

voucher = cursor.fetchone()
if voucher:
    guid, date, vtype, vnum, party, narr = voucher
    
    print(f"\nVoucher Details:")
    print(f"  GUID: {guid}")
    print(f"  Date: {date}")
    print(f"  Type: {vtype}")
    print(f"  Number: {vnum}")
    print(f"  Party: {party}")
    print(f"  Narration: {narr[:50] if narr else 'None'}...")
    
    # Get ledger entries for this voucher
    cursor.execute("""
        SELECT ledger, amount
        FROM trn_accounting
        WHERE guid = ?
        ORDER BY amount
    """, (guid,))
    
    entries = cursor.fetchall()
    
    print(f"\n  Ledger Entries ({len(entries)} entries):")
    print(f"  {'Ledger':<40} {'Dr/Cr':<5} {'Amount':>15}")
    print(f"  {'-'*40} {'-'*5} {'-'*15}")
    
    total_dr = 0
    total_cr = 0
    
    for ledger, amount in entries:
        if amount < 0:
            dr_cr = "Dr"
            amt = abs(amount)
            total_dr += amt
        else:
            dr_cr = "Cr"
            amt = abs(amount)
            total_cr += amt
        
        print(f"  {ledger:<40} {dr_cr:<5} {amt:>15,.2f}")
    
    print(f"  {'-'*40} {'-'*5} {'-'*15}")
    print(f"  {'Total':<40} {'':5} Dr: {total_dr:>12,.2f}")
    print(f"  {'':40} {'':5} Cr: {total_cr:>12,.2f}")

print('\n' + '=' * 80)
print('VOUCHER SUMMARY')
print('=' * 80)

# Count by type
cursor.execute("""
    SELECT voucher_type, COUNT(*) as count
    FROM trn_voucher
    GROUP BY voucher_type
    ORDER BY count DESC
""")

print("\nVouchers by Type:")
for vtype, count in cursor.fetchall():
    print(f"  {vtype:<20} : {count:>3} vouchers")

# Total entries
cursor.execute("SELECT COUNT(*) FROM trn_accounting")
total_entries = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM trn_voucher")
total_vouchers = cursor.fetchone()[0]

print(f"\nOverall:")
print(f"  Total Vouchers: {total_vouchers}")
print(f"  Total Entries: {total_entries}")
print(f"  Avg Entries per Voucher: {total_entries/total_vouchers:.1f}")

conn.close()
