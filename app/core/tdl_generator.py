"""
TDL XML Generator
Generates Tally Definition Language XML from YAML configuration
"""
import yaml
from typing import Dict, List, Optional
from pathlib import Path


class TDLGenerator:
    """Generate TDL XML from YAML configuration"""
    
    def __init__(self, yaml_file: str = "tally-export-config.yaml"):
        self.yaml_file = yaml_file
        self.config = self._load_yaml()
    
    def _load_yaml(self) -> Dict:
        """Load YAML configuration file"""
        yaml_path = Path(self.yaml_file)
        if not yaml_path.exists():
            raise FileNotFoundError(f"YAML config not found: {self.yaml_file}")
        
        with open(yaml_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def generate_ledger_xml(self, from_date: str = None, to_date: str = None) -> str:
        """Generate TDL XML for fetching ledgers - All 30 fields in XML format"""
        
        xml = '''<?xml version="1.0" encoding="utf-8"?>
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
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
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
        
        return xml
    
    def generate_group_xml(self) -> str:
        """Generate TDL XML for fetching groups with all 9 fields"""
        
        xml = '''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>GroupReport</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <REPORT NAME="GroupReport">
                        <FORMS>GroupForm</FORMS>
                    </REPORT>
                    <FORM NAME="GroupForm">
                        <PARTS>GroupPart</PARTS>
                    </FORM>
                    <PART NAME="GroupPart">
                        <LINES>GroupLine</LINES>
                        <REPEAT>GroupLine : Group</REPEAT>
                        <SCROLLED>Vertical</SCROLLED>
                    </PART>
                    <LINE NAME="GroupLine">
                        <FIELDS>FldGuid,FldName,FldParent,FldPrimaryGroup,FldIsRevenue,FldIsDeemedPositive,FldIsReserved,FldAffectsGrossProfit,FldSortPosition</FIELDS>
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
                    <FIELD NAME="FldPrimaryGroup">
                        <SET>$PrimaryGroup</SET>
                    </FIELD>
                    <FIELD NAME="FldIsRevenue">
                        <SET>if $$IsRevenue:$Name then "Yes" else "No"</SET>
                    </FIELD>
                    <FIELD NAME="FldIsDeemedPositive">
                        <SET>if $$IsDeemedPositive:$Name then "Yes" else "No"</SET>
                    </FIELD>
                    <FIELD NAME="FldIsReserved">
                        <SET>if $$IsReserved:$Name then "Yes" else "No"</SET>
                    </FIELD>
                    <FIELD NAME="FldAffectsGrossProfit">
                        <SET>if $$AffectsGrossProfit:$Name then "Yes" else "No"</SET>
                    </FIELD>
                    <FIELD NAME="FldSortPosition">
                        <SET>$SortPosition</SET>
                    </FIELD>
                    <COLLECTION NAME="Group">
                        <TYPE>Group</TYPE>
                    </COLLECTION>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''
        
        return xml
    
    def generate_voucher_xml(self, from_date: str, to_date: str) -> str:
        """Generate TDL XML for fetching vouchers with ledger entries"""
        
        xml = f'''<?xml version="1.0" encoding="utf-8"?>
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Collection</TYPE>
        <ID>VoucherCollection</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
                <SVFROMDATE TYPE="Date">{from_date}</SVFROMDATE>
                <SVTODATE TYPE="Date">{to_date}</SVTODATE>
            </STATICVARIABLES>
            <TDL>
                <TDLMESSAGE>
                    <COLLECTION NAME="VoucherCollection">
                        <TYPE>Voucher</TYPE>
                        <FETCH>*, AllLedgerEntries.*, AllInventoryEntries.*, BillAllocations.*, BankAllocations.*</FETCH>
                        <FILTER>NotCancelled</FILTER>
                    </COLLECTION>
                    <SYSTEM TYPE="Formulae" NAME="NotCancelled">NOT $IsCancelled AND NOT $IsOptional</SYSTEM>
                </TDLMESSAGE>
            </TDL>
        </DESC>
    </BODY>
</ENVELOPE>'''
        
        return xml
