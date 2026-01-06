"""
Full Sync: Import all 3,812 ledgers from Tally
Run this to sync all ledgers with updated 30-field code
"""
import sys
sys.path.append('..')

from app.services.tally_sync_service import TallySyncService
from app.db.database import get_db
from datetime import datetime

print("=" * 80)
print("FULL LEDGER SYNC - Import All 3,812 Ledgers")
print("=" * 80)
print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# Initialize database and sync service
db = next(get_db())
sync_service = TallySyncService(db)

try:
    print("\nStep 1: Clearing existing ledger data...")
    result = sync_service._sync_ledgers()
    
    print(f"\n{'=' * 80}")
    print("SYNC COMPLETED SUCCESSFULLY!")
    print("=" * 80)
    print(f"Ledgers synced: {result.get('ledgers_synced', 0)}")
    print(f"Duration: {result.get('duration', 0):.2f} seconds")
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    db.close()
