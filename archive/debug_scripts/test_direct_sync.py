"""
Direct test of sync with updated code
"""
import asyncio
from app.services.tally_sync_service import TallySyncService
from app.db.database import get_db

async def test_sync():
    print("=" * 80)
    print("Testing Direct Sync with Updated Code")
    print("=" * 80)
    
    db = next(get_db())
    sync_service = TallySyncService(db)
    
    try:
        result = await sync_service._sync_ledgers()
        print("\nSync completed!")
        print(f"Result: {result}")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_sync())
