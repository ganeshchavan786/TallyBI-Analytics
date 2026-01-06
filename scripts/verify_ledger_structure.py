"""
Verify mst_ledger table structure and data count
"""
import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

# Get table structure
cursor.execute('PRAGMA table_info(mst_ledger)')
columns = cursor.fetchall()

print("=" * 80)
print("MST_LEDGER TABLE STRUCTURE")
print("=" * 80)
print(f"\nTotal Columns: {len(columns)}\n")

for col in columns:
    col_id, col_name, col_type, not_null, default, pk = col
    print(f"{col_id+1:2}. {col_name:30} {col_type:15} {'PRIMARY KEY' if pk else ''}")

# Get row count
cursor.execute('SELECT COUNT(*) FROM mst_ledger')
count = cursor.fetchone()[0]

print(f"\n{'=' * 80}")
print(f"Total Ledgers in Database: {count}")
print("=" * 80)

# Sample data check
if count > 0:
    cursor.execute('SELECT name, email, mobile, gstn, bank_name FROM mst_ledger LIMIT 5')
    rows = cursor.fetchall()
    
    print("\nSample Data (First 5 ledgers):")
    print("-" * 80)
    for i, row in enumerate(rows, 1):
        print(f"\n{i}. Name: {row[0][:40]}")
        print(f"   Email: {row[1] or 'Empty'}")
        print(f"   Mobile: {row[2] or 'Empty'}")
        print(f"   GSTN: {row[3] or 'Empty'}")
        print(f"   Bank: {row[4] or 'Empty'}")

conn.close()
