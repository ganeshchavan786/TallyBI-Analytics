import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Get table structure
cursor.execute('PRAGMA table_info(mst_group)')
cols = cursor.fetchall()

print('=' * 80)
print('GROUPS TABLE STRUCTURE')
print('=' * 80)
print(f'\nTotal Columns: {len(cols)}\n')

for col in cols:
    print(f'{col[0] + 1}. {col[1]:30} {col[2]}')

# Get count
cursor.execute('SELECT COUNT(*) FROM mst_group')
count = cursor.fetchone()[0]

print(f'\n{"=" * 80}')
print(f'Total Groups in Database: {count}')
print('=' * 80)

# Sample data
cursor.execute('SELECT * FROM mst_group LIMIT 3')
rows = cursor.fetchall()

if rows:
    print('\nSample Groups:')
    for i, row in enumerate(rows, 1):
        print(f'\n{i}. {row[1]}')  # name
        print(f'   Parent: {row[2]}')  # parent

conn.close()
