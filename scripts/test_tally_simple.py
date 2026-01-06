"""
Simple Tally Connection Test - No Emojis
"""
import asyncio
import httpx


async def test_connection():
    """Test Tally connection"""
    print("=" * 60)
    print("Test 1: Tally Connection")
    print("=" * 60)
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get("http://localhost:9000")
            print(f"[OK] Tally accessible: Status {response.status_code}")
            return True
    except Exception as e:
        print(f"[ERROR] Cannot connect: {e}")
        return False


async def get_company():
    """Get company name"""
    print("\n" + "=" * 60)
    print("Test 2: Get Company Name")
    print("=" * 60)
    
    xml = """<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>CompanyInfo</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>ASCII (Comma Delimited)</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="CompanyInfo">
                        <FORMS>CompanyForm</FORMS>
                    </REPORT>
                    <FORM NAME="CompanyForm">
                        <PARTS>CompanyPart</PARTS>
                    </FORM>
                    <PART NAME="CompanyPart">
                        <LINES>CompanyLine</LINES>
                        <REPEAT>CompanyLine : Company</REPEAT>
                    </PART>
                    <LINE NAME="CompanyLine">
                        <FIELDS>FldName</FIELDS>
                    </LINE>
                    <FIELD NAME="FldName">
                        <SET>$Name</SET>
                    </FIELD>
                    <COLLECTION NAME="Company">
                        <TYPE>Company</TYPE>
                        <FILTER>FilterCompany</FILTER>
                    </COLLECTION>
                    <SYSTEM TYPE="Formulae" NAME="FilterCompany">$$IsEqual:##SVCurrentCompany:$Name</SYSTEM>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>"""
    
    try:
        content = xml.encode('utf-16')
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                "http://localhost:9000",
                content=content,
                headers={
                    'Content-Type': 'text/xml; charset=utf-16',
                    'Content-Length': str(len(content))
                }
            )
            
            result = response.content.decode('utf-16')
            
            print(f"\nRaw Response: '{result}'")
            print(f"Length: {len(result)} chars")
            
            if result.strip():
                name = result.replace('"', '').strip()
                print(f"\n[OK] Company: {name}")
                return name
            else:
                print(f"\n[ERROR] Empty response - Gateway screen or no company")
                return None
                
    except Exception as e:
        print(f"\n[ERROR] {e}")
        return None


async def test_ledgers():
    """Test ledger fetch"""
    print("\n" + "=" * 60)
    print("Test 3: Fetch Ledgers (CSV Format)")
    print("=" * 60)
    
    xml = """<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>LedgerExport</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:CSV</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="LedgerReport">
                        <FORMS>LedgerForm</FORMS>
                    </REPORT>
                    <FORM NAME="LedgerForm">
                        <PARTS>LedgerPart</PARTS>
                    </FORM>
                    <PART NAME="LedgerPart">
                        <LINES>LedgerLine</LINES>
                        <REPEAT>LedgerLine : Ledger</REPEAT>
                        <SCROLLED>Vertical</SCROLLED>
                    </PART>
                    <LINE NAME="LedgerLine">
                        <FIELDS>FldGuid,FldName,FldParent</FIELDS>
                    </LINE>
                    <FIELD NAME="FldGuid">
                        <SET>$Guid</SET>
                    </FIELD>
                    <FIELD NAME="FldName">
                        <SET>$Name</SET>
                    </FIELD>
                    <FIELD NAME="FldParent">
                        <SET>if $$IsEqual:$Parent:$$SysName:Primary then "" else $Parent</SET>
                    </FIELD>
                    <COLLECTION NAME="Ledger">
                        <TYPE>Ledger</TYPE>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>"""
    
    try:
        content = xml.encode('utf-16')
        
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "http://localhost:9000",
                content=content,
                headers={
                    'Content-Type': 'text/xml; charset=utf-16',
                    'Content-Length': str(len(content))
                }
            )
            
            result = response.content.decode('utf-16')
            lines = [l for l in result.strip().split('\n') if l.strip()]
            
            print(f"\nTotal Ledgers: {len(lines)}")
            
            if lines:
                print(f"\nFirst 3 Ledgers:")
                for i, line in enumerate(lines[:3], 1):
                    print(f"  {i}. {line[:60]}...")
                return len(lines)
            else:
                print(f"\n[ERROR] No ledgers")
                return 0
                
    except Exception as e:
        print(f"\n[ERROR] {e}")
        return 0


async def main():
    print("\nTallyBI Debug Tool")
    print("=" * 60)
    
    # Test 1
    if not await test_connection():
        print("\n[STOP] Tally not accessible")
        return
    
    # Test 2
    company = await get_company()
    
    # Test 3
    count = await test_ledgers()
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Connection: OK")
    print(f"Company: {company if company else 'NOT DETECTED'}")
    print(f"Ledgers: {count}")
    
    if not company:
        print("\nSOLUTION:")
        print("  Tally madhe Gateway screen varun baher pada")
        print("  Alt+G press kara (Day Book)")
        print("  Punha test kara")
    
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
