import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Get table structure
cursor.execute('PRAGMA table_info(trn_voucher)')
cols = cursor.fetchall()

print('=' * 80)
print('VOUCHER TABLE STRUCTURE')
print('=' * 80)
print(f'\nTotal Columns: {len(cols)}\n')

for col in cols:
    print(f'{col[0] + 1}. {col[1]:30} {col[2]}')

# Get count
cursor.execute('SELECT COUNT(*) FROM trn_voucher')
count = cursor.fetchone()[0]

print(f'\n{"=" * 80}')
print(f'Total Vouchers in Database: {count}')
print('=' * 80)

# Sample data
cursor.execute('SELECT * FROM trn_voucher LIMIT 3')
rows = cursor.fetchall()

if rows:
    print('\nSample Vouchers:')
    for i, row in enumerate(rows, 1):
        print(f'\n{i}. GUID: {row[0]}')
        print(f'   Date: {row[1]}')
        print(f'   Type: {row[2]}')
        print(f'   Number: {row[3]}')

conn.close()
