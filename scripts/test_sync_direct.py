"""
Direct Sync Test - No Background Tasks
Test sync synchronously to see errors
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.tally_client import TallyClient
from app.core.tdl_generator import TDLGenerator
from app.core.tally_parser import TallyParser


async def test_direct_sync():
    """Test sync directly without FastAPI"""
    print("=" * 60)
    print("Direct Sync Test")
    print("=" * 60)
    
    # Initialize components
    client = TallyClient()
    generator = TDLGenerator()
    parser = TallyParser()
    
    # Test 1: Connection
    print("\n1. Testing connection...")
    try:
        status = await client.test_connection()
        print(f"   [OK] Connection: {status}")
    except Exception as e:
        print(f"   [ERROR] {e}")
        return
    
    # Test 2: Company info (skip if fails)
    print("\n2. Getting company info...")
    try:
        company_info = await client.get_company_info()
        print(f"   [OK] Company: {company_info['name']}")
        print(f"   [OK] Books From: {company_info['books_from']}")
    except Exception as e:
        print(f"   [WARNING] Company info failed: {e}")
        print(f"   [INFO] Continuing anyway to test data fetch...")
    
    # Test 3: Fetch groups
    print("\n3. Fetching groups...")
    try:
        xml = generator.generate_group_xml()
        print(f"   Generated TDL XML ({len(xml)} chars)")
        
        response = await client.fetch_data(xml)
        print(f"   Received response ({len(response)} chars)")
        print(f"   First 200 chars: {response[:200]}")
        
        groups = parser.parse_groups(response)
        print(f"   [OK] Parsed {len(groups)} groups")
        
        if groups:
            print(f"   Sample: {groups[0]}")
        
    except Exception as e:
        print(f"   [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Test 4: Fetch ledgers
    print("\n4. Fetching ledgers...")
    try:
        xml = generator.generate_ledger_xml()
        print(f"   Generated TDL XML ({len(xml)} chars)")
        
        response = await client.fetch_data(xml)
        print(f"   Received response ({len(response)} chars)")
        print(f"   First 200 chars: {response[:200]}")
        
        ledgers = parser.parse_ledgers(response)
        print(f"   [OK] Parsed {len(ledgers)} ledgers")
        
        if ledgers:
            print(f"   Sample: {ledgers[0]}")
        
    except Exception as e:
        print(f"   [ERROR] {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Groups: {len(groups)}")
    print(f"Ledgers: {len(ledgers)}")
    print("\nIf counts are > 0, sync logic is working!")
    print("Problem might be in database save operation.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_direct_sync())
