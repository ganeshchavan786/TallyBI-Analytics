import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()

print('=' * 80)
print('ALL TABLES IN DATABASE')
print('=' * 80)
for table in tables:
    print(f'- {table[0]}')

# Check for voucher-related tables
print('\n' + '=' * 80)
print('VOUCHER-RELATED TABLES')
print('=' * 80)

voucher_tables = [t[0] for t in tables if 'voucher' in t[0].lower() or 'trn' in t[0].lower()]

for table_name in voucher_tables:
    cursor.execute(f'PRAGMA table_info({table_name})')
    cols = cursor.fetchall()
    
    cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
    count = cursor.fetchone()[0]
    
    print(f'\n{table_name.upper()} ({count} records):')
    for col in cols:
        print(f'  {col[1]:30} {col[2]}')

conn.close()
