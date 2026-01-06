"""
POC: Test UPDATED TDL Request with ALL 32 Fields
This uses the NEW updated TDL that requests all 32 fields
"""
import requests
from datetime import datetime

TALLY_URL = "http://localhost:9000"

# UPDATED TDL - Now requests ALL 32 fields (from updated tdl_generator.py)
tdl_request = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>LedgerReport</ID>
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
                        <FIELDS>FldGuid,FldName,FldParent,FldAlias,FldDescription,FldNotes,FldIsRevenue,FldIsDeemedPositive,FldOpeningBalance,FldClosingBalance,FldMailingName,FldMailingAddress,FldMailingState,FldMailingCountry,FldMailingPincode,FldEmail,FldMobile,FldITPAN,FldGSTN,FldGSTRegistrationType,FldGSTSupplyType,FldGSTDutyHead,FldTaxRate,FldBankAccountHolder,FldBankAccountNumber,FldBankIFSC,FldBankSWIFT,FldBankName,FldBankBranch,FldBillCreditPeriod</FIELDS>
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
                    <FIELD NAME="FldAlias">
                        <SET>$OnlyAlias</SET>
                    </FIELD>
                    <FIELD NAME="FldDescription">
                        <SET>$Description</SET>
                    </FIELD>
                    <FIELD NAME="FldNotes">
                        <SET>$Notes</SET>
                    </FIELD>
                    <FIELD NAME="FldIsRevenue">
                        <SET>$IsRevenue</SET>
                    </FIELD>
                    <FIELD NAME="FldIsDeemedPositive">
                        <SET>$IsDeemedPositive</SET>
                    </FIELD>
                    <FIELD NAME="FldOpeningBalance">
                        <SET>$OpeningBalance</SET>
                    </FIELD>
                    <FIELD NAME="FldClosingBalance">
                        <SET>$ClosingBalance</SET>
                    </FIELD>
                    <FIELD NAME="FldMailingName">
                        <SET>$MailingName</SET>
                    </FIELD>
                    <FIELD NAME="FldMailingAddress">
                        <SET>$Address</SET>
                    </FIELD>
                    <FIELD NAME="FldMailingState">
                        <SET>$LedgerStateName</SET>
                    </FIELD>
                    <FIELD NAME="FldMailingCountry">
                        <SET>$LedgerCountryName</SET>
                    </FIELD>
                    <FIELD NAME="FldMailingPincode">
                        <SET>$Pincode</SET>
                    </FIELD>
                    <FIELD NAME="FldEmail">
                        <SET>$Email</SET>
                    </FIELD>
                    <FIELD NAME="FldMobile">
                        <SET>$LedgerMobile</SET>
                    </FIELD>
                    <FIELD NAME="FldITPAN">
                        <SET>$IncomeTaxNumber</SET>
                    </FIELD>
                    <FIELD NAME="FldGSTN">
                        <SET>$PartyGSTIN</SET>
                    </FIELD>
                    <FIELD NAME="FldGSTRegistrationType">
                        <SET>$GSTRegistrationType</SET>
                    </FIELD>
                    <FIELD NAME="FldGSTSupplyType">
                        <SET>$TypeOfSupply</SET>
                    </FIELD>
                    <FIELD NAME="FldGSTDutyHead">
                        <SET>$GSTDutyHead</SET>
                    </FIELD>
                    <FIELD NAME="FldTaxRate">
                        <SET>$TaxRate</SET>
                    </FIELD>
                    <FIELD NAME="FldBankAccountHolder">
                        <SET>$BankAccountHolderName</SET>
                    </FIELD>
                    <FIELD NAME="FldBankAccountNumber">
                        <SET>$BankAccountNumber</SET>
                    </FIELD>
                    <FIELD NAME="FldBankIFSC">
                        <SET>$BankIFSCCode</SET>
                    </FIELD>
                    <FIELD NAME="FldBankSWIFT">
                        <SET>$BankSWIFTCode</SET>
                    </FIELD>
                    <FIELD NAME="FldBankName">
                        <SET>$BankName</SET>
                    </FIELD>
                    <FIELD NAME="FldBankBranch">
                        <SET>$BankBranch</SET>
                    </FIELD>
                    <FIELD NAME="FldBillCreditPeriod">
                        <SET>$BillCreditPeriod</SET>
                    </FIELD>
                    <COLLECTION NAME="Ledger">
                        <TYPE>Ledger</TYPE>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''

print("=" * 80)
print("POC: Testing UPDATED TDL Request - ALL 32 FIELDS")
print("=" * 80)
print("\nOLD Request: 9 fields")
print("NEW Request: 32 fields (+23 new fields)")
print("\nNew fields include:")
print("  - Contact: Email, Mobile")
print("  - Address: MailingName, Address, State, Country, Pincode")
print("  - Tax: PAN, GSTN, GST Type, Tax Rate")
print("  - Bank: Bank Name, Account Number, IFSC, SWIFT, Branch")
print("  - Balance: Closing Balance")
print("\nSending request to Tally...")

try:
    response = requests.post(
        TALLY_URL,
        data=tdl_request.encode('utf-8'),
        headers={'Content-Type': 'application/xml'},
        timeout=60
    )
    
    if response.status_code == 200:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"updated_32fields_response_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(response.text)
        
        lines = response.text.split('\n')
        
        print(f"\n{'='*80}")
        print("SUCCESS!")
        print("=" * 80)
        print(f"Response size: {len(response.text):,} chars")
        print(f"Total lines: {len(lines):,}")
        print(f"Saved: {filename}")
        
        # Count unique field tags
        field_tags = set()
        for line in lines[:500]:
            if '<FLD' in line:
                tag = line.strip().split('>')[0].replace('<', '')
                field_tags.add(tag)
        
        print(f"\nUnique field tags found: {len(field_tags)}")
        print("\nField tags in response:")
        for i, tag in enumerate(sorted(field_tags), 1):
            print(f"  {i:2}. {tag}")
        
        print(f"\n{'='*80}")
        print("First 30 lines of response:")
        print("=" * 80)
        for i, line in enumerate(lines[:30], 1):
            print(f"{i:3}. {line[:75]}")
        
        # Check for new fields
        print(f"\n{'='*80}")
        print("Checking for NEW fields (that weren't in old request):")
        print("=" * 80)
        
        new_fields = [
            'FLDCLOSINGBALANCE', 'FLDMAILINGNAME', 'FLDMAILINGADDRESS', 
            'FLDMAILINGSTATE', 'FLDEMAIL', 'FLDMOBILE', 'FLDITPAN', 
            'FLDGSTN', 'FLDBANKNAME', 'FLDBANKACCOUNTNUMBER'
        ]
        
        response_upper = response.text.upper()
        for field in new_fields:
            if field in response_upper:
                print(f"  ✅ {field} - FOUND in response!")
            else:
                print(f"  ❌ {field} - NOT found")
        
        print(f"\n{'='*80}")
        print(f"Next: Check {filename} for complete response")
        print("=" * 80)
        
    else:
        print(f"\nError: {response.status_code}")
        print(response.text[:500])
        
except requests.exceptions.Timeout:
    print("\nTimeout! Response taking >60 seconds")
    print("This is normal for large datasets")
    print("Try: Reduce timeout or optimize Tally performance")
    
except requests.exceptions.ConnectionError:
    print("\nConnection Error!")
    print("Check: Tally running on port 9000?")
    
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
