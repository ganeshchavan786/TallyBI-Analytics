import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Get all trn_ tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'trn_%' ORDER BY name")
tables = cursor.fetchall()

print('=' * 80)
print('TRANSACTION TABLES STATUS')
print('=' * 80)

synced = []
empty = []

for table in tables:
    table_name = table[0]
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    
    status = "SYNCED" if count > 0 else "EMPTY"
    print(f"{table_name:40} : {count:>6} records  [{status}]")
    
    if count > 0:
        synced.append((table_name, count))
    else:
        empty.append(table_name)

print('\n' + '=' * 80)
print('SUMMARY')
print('=' * 80)

print(f"\nSYNCED TABLES ({len(synced)}):")
for table, count in synced:
    print(f"  - {table:35} : {count:>6} records")

print(f"\nEMPTY TABLES ({len(empty)}):")
for table in empty:
    print(f"  - {table}")

print(f"\nTotal Transaction Tables: {len(tables)}")
print(f"Synced: {len(synced)}")
print(f"Empty: {len(empty)}")

conn.close()
