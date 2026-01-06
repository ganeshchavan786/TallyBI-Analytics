"""
Check Priority 1 Tables Results After Sync
"""
import sqlite3
import sys

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

print('=' * 80)
print('PRIORITY 1 TABLES - SYNC RESULTS')
print('=' * 80)

# Get counts
tables = {
    'trn_voucher': 'Voucher Headers',
    'trn_accounting': 'Ledger Entries',
    'trn_inventory': 'Inventory Entries',
    'trn_bill': 'Bill Allocations',
    'trn_bank': 'Bank Allocations'
}

print('\nTable Counts:')
print('-' * 80)

results = {}
for table, description in tables.items():
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    results[table] = count
    status = '✅ SYNCED' if count > 0 else '❌ EMPTY'
    print(f'{description:30} : {count:>6} records  [{status}]')

print('\n' + '=' * 80)
print('SUMMARY')
print('=' * 80)

synced = sum(1 for c in results.values() if c > 0)
total = len(results)

print(f'\nSynced Tables: {synced}/{total}')
print(f'Total Records: {sum(results.values())}')

if results['trn_voucher'] > 0:
    print(f'\nAverage per Voucher:')
    print(f'  - Ledger entries: {results["trn_accounting"] / results["trn_voucher"]:.1f}')
    if results['trn_inventory'] > 0:
        print(f'  - Inventory entries: {results["trn_inventory"] / results["trn_voucher"]:.1f}')
    if results['trn_bill'] > 0:
        print(f'  - Bill entries: {results["trn_bill"] / results["trn_voucher"]:.1f}')
    if results['trn_bank'] > 0:
        print(f'  - Bank entries: {results["trn_bank"] / results["trn_voucher"]:.1f}')

# Sample data
if results['trn_inventory'] > 0:
    print('\n' + '=' * 80)
    print('SAMPLE INVENTORY ENTRY')
    print('=' * 80)
    cursor.execute("""
        SELECT item, quantity, rate, amount, godown
        FROM trn_inventory
        LIMIT 1
    """)
    row = cursor.fetchone()
    if row:
        print(f'\nItem: {row[0]}')
        print(f'Quantity: {row[1]}')
        print(f'Rate: {row[2]}')
        print(f'Amount: {row[3]}')
        print(f'Godown: {row[4] or "N/A"}')

if results['trn_bill'] > 0:
    print('\n' + '=' * 80)
    print('SAMPLE BILL ENTRY')
    print('=' * 80)
    cursor.execute("""
        SELECT name, ledger, amount, billtype
        FROM trn_bill
        LIMIT 1
    """)
    row = cursor.fetchone()
    if row:
        print(f'\nBill Name: {row[0]}')
        print(f'Ledger: {row[1]}')
        print(f'Amount: {row[2]}')
        print(f'Bill Type: {row[3]}')

if results['trn_bank'] > 0:
    print('\n' + '=' * 80)
    print('SAMPLE BANK ENTRY')
    print('=' * 80)
    cursor.execute("""
        SELECT transaction_type, instrument_number, bank_name, amount
        FROM trn_bank
        LIMIT 1
    """)
    row = cursor.fetchone()
    if row:
        print(f'\nTransaction Type: {row[0]}')
        print(f'Instrument Number: {row[1]}')
        print(f'Bank Name: {row[2]}')
        print(f'Amount: {row[3]}')

print('\n' + '=' * 80)
print('STATUS: ' + ('✅ SUCCESS - All Priority 1 tables synced!' if synced == total else f'⚠️  PARTIAL - {synced}/{total} tables synced'))
print('=' * 80)

conn.close()
