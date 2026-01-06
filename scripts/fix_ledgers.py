"""
Fix Ledgers - Direct Save Script
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.core.tdl_generator import TDLGenerator
from app.core.tally_parser import TallyParser
from app.services.tally_client import TallyClient

async def fix_ledgers():
    print("=" * 60)
    print("FIX LEDGERS - DIRECT SAVE")
    print("=" * 60)
    
    # Create database connection
    DATABASE_URL = "sqlite:///./tally.db"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = SessionLocal()
    
    try:
        # 1. Fetch ledgers from Tally
        print("\n1. Fetching ledgers from Tally...")
        tdl_gen = TDLGenerator()
        xml = tdl_gen.generate_ledger_xml()
        
        client = TallyClient()
        response = await client.fetch_data(xml)
        
        parser = TallyParser()
        ledgers = parser.parse_ledgers(response)
        print(f"Fetched {len(ledgers)} ledgers")
        
        if not ledgers:
            print("ERROR: No ledgers fetched!")
            return
        
        # 2. Clear existing data
        print("\n2. Clearing existing data...")
        result = db.execute(text("DELETE FROM mst_ledger"))
        print(f"Cleared {result.rowcount} existing records")
        
        # 3. Save all ledgers
        print("\n3. Saving ledgers...")
        inserted = 0
        failed = 0
        
        for i, ledger in enumerate(ledgers):
            try:
                db.execute(text("""
                    INSERT INTO mst_ledger (guid, name, parent, opening_balance, alias, description, notes, is_revenue, is_deemedpositive)
                    VALUES (:guid, :name, :parent, :opening_balance, :alias, :description, :notes, :is_revenue, :is_deemedpositive)
                """), {
                    'guid': ledger.get('guid'),
                    'name': ledger.get('name'),
                    'parent': ledger.get('parent'),
                    'opening_balance': ledger.get('opening_balance', 0),
                    'alias': ledger.get('alias') or '',
                    'description': ledger.get('description') or '',
                    'notes': ledger.get('notes') or '',
                    'is_revenue': ledger.get('is_revenue'),
                    'is_deemedpositive': ledger.get('is_deemedpositive')
                })
                inserted += 1
                
                # Progress every 500 records
                if inserted % 500 == 0:
                    print(f"   Progress: {inserted}/{len(ledgers)}")
                    
            except Exception as e:
                failed += 1
                if failed <= 5:  # Show first 5 errors only
                    print(f"   ERROR saving {ledger.get('name')}: {e}")
        
        # 4. Commit
        db.commit()
        print(f"\n4. Results:")
        print(f"   Inserted: {inserted}")
        print(f"   Failed: {failed}")
        
        # 5. Verify
        result = db.execute(text("SELECT COUNT(*) FROM mst_ledger"))
        count = result.scalar()
        print(f"   Verified: {count} records in database")
        
        if count > 0:
            print("\nSUCCESS: Ledgers saved successfully!")
            print("Check: http://localhost:8000/ledgers.html")
        else:
            print("\nERROR: No records saved!")
        
    except Exception as e:
        print(f"ERROR: Fix failed: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(fix_ledgers())
