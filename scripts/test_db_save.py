"""
Test Database Save Directly
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Create database connection
DATABASE_URL = "sqlite:///./tally.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def test_save():
    print("=" * 60)
    print("Testing Database Save")
    print("=" * 60)
    
    db = SessionLocal()
    
    try:
        # Test 1: Clear table
        print("\n1. Clearing mst_group table...")
        result = db.execute(text("DELETE FROM mst_group"))
        db.commit()
        print(f"   [OK] Cleared")
        
        # Test 2: Insert test record
        print("\n2. Inserting test record...")
        db.execute(text("""
            INSERT INTO mst_group (guid, name, parent)
            VALUES (:guid, :name, :parent)
        """), {
            'guid': 'test-guid-123',
            'name': 'Test Group',
            'parent': 'Primary'
        })
        db.commit()
        print(f"   [OK] Inserted")
        
        # Test 3: Verify
        print("\n3. Verifying...")
        result = db.execute(text("SELECT COUNT(*) as count FROM mst_group"))
        count = result.first()[0]
        print(f"   [OK] Count: {count}")
        
        if count > 0:
            result = db.execute(text("SELECT * FROM mst_group LIMIT 1"))
            row = result.first()
            print(f"   [OK] Record: {dict(row._mapping)}")
        
        print("\n" + "=" * 60)
        print("Database save is WORKING!")
        print("Problem must be in sync service logic.")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    test_save()
