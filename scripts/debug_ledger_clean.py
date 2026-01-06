"""
Debug Ledger Save Operation
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

def debug_ledger_save():
    print("=" * 60)
    print("DEBUG LEDGER SAVE")
    print("=" * 60)
    
    # Create database connection
    DATABASE_URL = "sqlite:///./tally.db"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = SessionLocal()
    
    try:
        # Test simple insert
        print("\n1. Testing simple insert...")
        
        # Clear existing data
        result = db.execute(text("DELETE FROM mst_ledger"))
        print(f"Cleared {result.rowcount} existing records")
        
        # Try to save test ledger
        test_ledger = {
            'guid': 'test-guid-123',
            'name': 'Test Ledger',
            'parent': 'Test Parent',
            'opening_balance': 1000.0,
            'alias': '',
            'description': '',
            'notes': '',
            'is_revenue': None,
            'is_deemedpositive': None
        }
        
        print(f"Saving test ledger: {test_ledger}")
        
        db.execute(text("""
            INSERT INTO mst_ledger (guid, name, parent, opening_balance, alias, description, notes, is_revenue, is_deemedpositive)
            VALUES (:guid, :name, :parent, :opening_balance, :alias, :description, :notes, :is_revenue, :is_deemedpositive)
        """), test_ledger)
        
        db.commit()
        print("SUCCESS: Test ledger saved successfully")
        
        # Verify
        result = db.execute(text("SELECT COUNT(*) FROM mst_ledger"))
        count = result.scalar()
        print(f"SUCCESS: Verified {count} records in database")
        
        # Show the saved record
        result = db.execute(text("SELECT * FROM mst_ledger LIMIT 1"))
        record = result.first()
        print(f"SUCCESS: Saved record: {dict(record._mapping)}")
        
    except Exception as e:
        print(f"ERROR: Database save failed: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    debug_ledger_save()
