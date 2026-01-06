"""
Test Tally Connection and Debug
Direct test without FastAPI
"""
import asyncio
import httpx


async def test_tally_connection():
    """Test basic Tally connection"""
    print("=" * 60)
    print("Testing Tally Connection")
    print("=" * 60)
    
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get("http://localhost:9000")
            print(f"✅ Tally is accessible: {response.status_code}")
    except Exception as e:
        print(f"❌ Cannot connect to Tally: {e}")
        return False
    
    return True


async def get_company_info():
    """Get current company info from Tally"""
    print("\n" + "=" * 60)
    print("Getting Company Info (Current Company)")
    print("=" * 60)
    
    # XML request for current company
    xml_request = """<?xml version="1.0" encoding="utf-8"?>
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
        content = xml_request.encode('utf-16')
        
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
            
            print(f"\n📄 Raw Response:")
            print(f"{result}")
            print(f"\n📊 Response Length: {len(result)} characters")
            
            if result.strip():
                company_name = result.replace('"', '').strip()
                print(f"\n✅ Company Name: '{company_name}'")
                return company_name
            else:
                print(f"\n❌ Empty response - No company is open or on Gateway screen")
                return None
                
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return None


async def test_ledger_fetch():
    """Test fetching ledgers"""
    print("\n" + "=" * 60)
    print("Testing Ledger Fetch")
    print("=" * 60)
    
    xml_request = """<?xml version="1.0" encoding="utf-8"?>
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
                <SVEXPORTFORMAT>ASCII (Comma Delimited)</SVEXPORTFORMAT>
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
                        <SET>$Parent</SET>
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
        content = xml_request.encode('utf-16')
        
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
            
            # Count lines
            lines = [line for line in result.strip().split('\n') if line.strip()]
            
            print(f"\n📊 Total Ledgers: {len(lines)}")
            
            if lines:
                print(f"\n📄 First 5 Ledgers:")
                for i, line in enumerate(lines[:5], 1):
                    print(f"  {i}. {line}")
                
                return len(lines)
            else:
                print(f"\n❌ No ledgers found")
                return 0
                
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return 0


async def main():
    """Run all tests"""
    print("\nTallyBI - Tally Connection Debug Tool\n")
    
    # Test 1: Basic connection
    if not await test_tally_connection():
        print("\n❌ Cannot proceed - Tally is not accessible")
        return
    
    # Test 2: Get company info
    company = await get_company_info()
    
    # Test 3: Fetch ledgers
    ledger_count = await test_ledger_fetch()
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Tally Connection: ✅")
    print(f"Company Open: {'✅ ' + company if company else '❌ No company or on Gateway screen'}")
    print(f"Ledgers Found: {ledger_count}")
    
    if not company:
        print("\nSOLUTION:")
        print("   1. Tally madhe Gateway screen varun baher pada")
        print("   2. Konatahi voucher/ledger screen var ja")
        print("   3. Kinva Alt+G press kara (Day Book)")
        print("   4. Punha sync try kara")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
