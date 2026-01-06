"""
UI Debug Script - Test all pages and functionality
"""
import asyncio
import httpx
from pathlib import Path


async def test_ui_pages():
    """Test all UI pages"""
    print("=" * 60)
    print("TallyBI UI Debug Test")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    
    pages = [
        ("/", "Dashboard"),
        ("/ledgers.html", "Ledgers Page"),
        ("/sync.html", "Sync Page"),
        ("/vouchers.html", "Vouchers Page"),
        ("/reports.html", "Reports Page")
    ]
    
    async with httpx.AsyncClient(timeout=10) as client:
        for path, name in pages:
            url = base_url + path
            try:
                print(f"\n📄 Testing {name}: {url}")
                response = await client.get(url)
                
                if response.status_code == 200:
                    print(f"   ✅ Status: {response.status_code}")
                    print(f"   📏 Size: {len(response.content)} bytes")
                    
                    # Check for key elements
                    content = response.text.lower()
                    
                    if "dashboard" in content or "stats" in content:
                        print(f"   📊 Contains dashboard/stats")
                    
                    if "ledgers" in content:
                        print(f"   📋 Contains ledgers")
                    
                    if "sync" in content:
                        print(f"   🔄 Contains sync")
                    
                    if "vouchers" in content:
                        print(f"   🧾 Contains vouchers")
                    
                    if "reports" in content:
                        print(f"   📈 Contains reports")
                        
                else:
                    print(f"   ❌ Status: {response.status_code}")
                    print(f"   📄 Error: {response.text[:200]}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")


async def test_api_endpoints():
    """Test API endpoints"""
    print("\n" + "=" * 60)
    print("API Endpoints Test")
    print("=" * 60)
    
    base_url = "http://localhost:8000/api/v1"
    
    endpoints = [
        ("/ledgers?limit=5", "Ledgers API"),
        ("/groups?limit=5", "Groups API"),
        ("/vouchers?limit=5", "Vouchers API"),
        ("/sync/status", "Sync Status API")
    ]
    
    async with httpx.AsyncClient(timeout=10) as client:
        for path, name in endpoints:
            url = base_url + path
            try:
                print(f"\n🔌 Testing {name}: {url}")
                response = await client.get(url)
                
                if response.status_code == 200:
                    print(f"   ✅ Status: {response.status_code}")
                    print(f"   📊 Response: {response.text[:200]}...")
                else:
                    print(f"   ❌ Status: {response.status_code}")
                    print(f"   📄 Error: {response.text[:200]}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")


async def test_static_assets():
    """Test static assets"""
    print("\n" + "=" * 60)
    print("Static Assets Test")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    
    assets = [
        ("/assets/css/main.css", "Main CSS"),
        ("/assets/js/api.js", "API JavaScript"),
        ("/assets/js/utils.js", "Utils JavaScript"),
        ("/assets/js/dashboard.js", "Dashboard JavaScript")
    ]
    
    async with httpx.AsyncClient(timeout=10) as client:
        for path, name in assets:
            url = base_url + path
            try:
                print(f"\n🎨 Testing {name}: {url}")
                response = await client.get(url)
                
                if response.status_code == 200:
                    print(f"   ✅ Status: {response.status_code}")
                    print(f"   📏 Size: {len(response.content)} bytes")
                else:
                    print(f"   ❌ Status: {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")


def check_files_exist():
    """Check if all required files exist"""
    print("\n" + "=" * 60)
    print("File Existence Check")
    print("=" * 60)
    
    base_path = Path("D:/Project/Katara Dental/TDL/Pramit/TallyBI")
    
    files = [
        ("frontend/index.html", "Dashboard HTML"),
        ("frontend/ledgers.html", "Ledgers HTML"),
        ("frontend/sync.html", "Sync HTML"),
        ("frontend/vouchers.html", "Vouchers HTML"),
        ("frontend/reports.html", "Reports HTML"),
        ("frontend/assets/css/main.css", "Main CSS"),
        ("frontend/assets/js/api.js", "API JS"),
        ("frontend/assets/js/utils.js", "Utils JS"),
        ("frontend/assets/js/dashboard.js", "Dashboard JS")
    ]
    
    for file_path, name in files:
        full_path = base_path / file_path
        if full_path.exists():
            print(f"   ✅ {name}: {file_path}")
        else:
            print(f"   ❌ {name}: {file_path} (MISSING)")


async def main():
    """Run all tests"""
    print("🔍 TallyBI UI Debug Tool")
    print("=" * 60)
    
    # Check files first
    check_files_exist()
    
    # Test UI pages
    await test_ui_pages()
    
    # Test API endpoints
    await test_api_endpoints()
    
    # Test static assets
    await test_static_assets()
    
    print("\n" + "=" * 60)
    print("Debug Complete!")
    print("=" * 60)
    print("\n📋 Summary:")
    print("1. Check if all files exist ✅/❌")
    print("2. Check if all pages load (200 status)")
    print("3. Check if API endpoints work")
    print("4. Check if static assets load")
    print("\n🎯 If any ❌ found, that's the issue to fix!")


if __name__ == "__main__":
    asyncio.run(main())
