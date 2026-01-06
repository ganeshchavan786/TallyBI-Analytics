"""
Clear all ledger data and verify database is empty
"""
import sqlite3

conn = sqlite3.connect('tally.db')
cursor = conn.cursor()

print("=" * 80)
print("STEP 1: Clearing All Ledger Data")
print("=" * 80)

# Check current count
cursor.execute('SELECT COUNT(*) FROM mst_ledger')
before_count = cursor.fetchone()[0]
print(f"\nBefore: {before_count} ledgers in database")

# Delete all ledgers
cursor.execute('DELETE FROM mst_ledger')
conn.commit()

# Verify deletion
cursor.execute('SELECT COUNT(*) FROM mst_ledger')
after_count = cursor.fetchone()[0]
print(f"After: {after_count} ledgers in database")

if after_count == 0:
    print("\n✅ SUCCESS: Database cleared successfully!")
else:
    print(f"\n❌ ERROR: Still {after_count} ledgers remaining!")

conn.close()

print("\n" + "=" * 80)
print("STEP 2: Now Run Full Sync from UI")
print("=" * 80)
print("\n1. Go to: http://localhost:8000/sync.html")
print("2. Click 'Start Sync' button")
print("3. Wait for completion")
print("4. Run: python scripts\\verify_ledger_structure.py")
print("\nExpected result: 3,812 ledgers")
print("=" * 80)
