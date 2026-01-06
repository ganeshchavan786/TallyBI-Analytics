"""
Debug Ledger Save Operation
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.core.tdl_generator import TDLGenerator
from app.core.tally_parser import TallyParser
from app.services.tally_client import TallyClient

async def debug_ledger_save():
    print("=" * 60)
    print("DEBUG LEDGER SAVE")
    print("=" * 60)
    
    # Create database connection
    DATABASE_URL = "sqlite:///./tally.db"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False")
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = SessionLocal()
    
    try:
        # 1. Generate TDL
        print("\n1. Generating TDL...")
        tdl_gen = TDLGenerator()
        xml = tdl_gen.generate_ledger_xml()
        print(f"Generated XML ({len(xml)} chars)")
        
        # 2. Fetch from Tally
        print("\n2. Fetching from Tally...")
        client = TallyClient()
        response = await client.fetch_data(xml)
        print(f"Received response ({len(response)} chars)")
        
        # 3. Parse response
        print("\n3. Parsing response...")
        parser = TallyParser()
        ledgers = parser.parse_ledgers(response)
        print(f"Parsed {len(ledgers)} ledgers")
        
        if ledgers:
            print(f"Sample ledger: {ledgers[0]}")
            print(f"Sample ledger types: {[(k, type(v)) for k, v in ledgers[0].items()]}")
        
        # 4. Test database save with first ledger
        print("\n4. Testing database save...")
        if ledgers:
            try:
                # Clear existing data
                result = db.execute(text("DELETE FROM mst_ledger"))
                print(f"Cleared {result.rowcount} existing records")
                
                # Try to save first ledger
                ledger = ledgers[0]
                print(f"Saving ledger: {ledger}")
                
                db.execute(text("""
                    INSERT INTO mst_ledger (guid, name, parent, opening_balance, alias, description, notes, is_revenue, is_deemedpositive)
                    VALUES (:guid, :name, :parent, :opening_balance, :alias, :description, :notes, :is_revenue, :is_deemedpositive)
                """), {
                    'guid': ledger.get('guid'),
                    'name': ledger.get('name'),
                    'parent': ledger.get('parent'),
                    'opening_balance': ledger.get('opening_balance', 0),
                    'alias': ledger.get('alias', ''),
                    'description': ledger.get('description', ''),
                    'notes': ledger.get('notes', ''),
                    'is_revenue': ledger.get('is_revenue'),
                    'is_deemedpositive': ledger.get('is_deemedpositive')
                })
                
                db.commit()
                print("✅ First ledger saved successfully")
                
                # Verify
                result = db.execute(text("SELECT COUNT(*) FROM mst_ledger"))
                count = result.scalar()
                print(f"✅ Verified: {count} records in database")
                
            except Exception as e:
                print(f"❌ Database save failed: {e}")
                import traceback
                traceback.print_exc()
                db.rollback()
        
    except Exception as e:
        print(f"❌ Debug failed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(debug_ledger_save())
