"""
Check if AlterID is stored in config table
"""
import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

print("=" * 80)
print("CONFIG TABLE - AlterID Status")
print("=" * 80)

cursor.execute('SELECT name, value FROM config')
rows = cursor.fetchall()

if rows:
    print(f"\nTotal config entries: {len(rows)}\n")
    for row in rows:
        print(f"{row[0]}: {row[1]}")
else:
    print("\nConfig table is EMPTY!")
    print("AlterID tracking not implemented yet.")

conn.close()

print("\n" + "=" * 80)
print("AlterID Fields Needed for Incremental Sync:")
print("=" * 80)
print("1. Last AlterID Master - Tracks master data changes")
print("2. Last AlterID Transaction - Tracks voucher changes")
print("\nThese are stored in config table, NOT in ledger table.")
print("=" * 80)
