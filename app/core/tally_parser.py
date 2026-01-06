"""
Tally Response Parser
Parses XML responses from Tally into Python dictionaries
"""
import re
from typing import List, Dict
from datetime import datetime


class TallyParser:
    """Parse Tally XML responses"""
    
    @staticmethod
    def parse_xml_response(response: str, field_mapping: Dict[str, str]) -> List[Dict]:
        """
        Parse XML response from Tally
        
        Args:
            response: XML string from Tally with field tags
            field_mapping: Dict mapping XML tag names to database field names
            
        Returns:
            List of dictionaries with parsed data
        """
        if not response or response.strip() == '':
            return []
        
        results = []
        
        # Parse entire response at once, not line by line
        # Find all occurrences of each field across the entire response
        for xml_tag, db_field in field_mapping.items():
            pattern = f'<{xml_tag}>(.*?)</{xml_tag}>'
            matches = re.findall(pattern, response, re.DOTALL)
            
            # Store matches for this field
            for i, match in enumerate(matches):
                if i >= len(results):
                    results.append({})
                results[i][db_field] = TallyParser._convert_value(match.strip())
        
        return results
    
    @staticmethod
    def _parse_csv_line(line: str) -> List[str]:
        """Parse a CSV line handling quoted values"""
        values = []
        current = ''
        in_quotes = False
        
        for char in line:
            if char == '"':
                in_quotes = not in_quotes
            elif char == ',' and not in_quotes:
                values.append(current)
                current = ''
            else:
                current += char
        
        values.append(current)  # Add last value
        return values
    
    @staticmethod
    def _convert_value(value: str):
        """Convert string value to appropriate type"""
        # Remove quotes
        value = value.strip('"').strip()
        
        # Empty value - return empty string instead of None for database compatibility
        if not value or value == '':
            return ''
        
        # Handle decimal numbers with commas (Indian format: 1,23,456.78)
        # Skip conversion for very long numbers (likely phone numbers, account numbers, etc.)
        if len(value) <= 10:
            try:
                # Remove commas before converting to float
                clean_value = value.replace(',', '')
                if '.' in clean_value:
                    return float(clean_value)
                else:
                    return int(clean_value)
            except ValueError:
                pass
        
        # Try to convert to date
        if re.match(r'\d{8}', value):  # YYYYMMDD format
            try:
                return datetime.strptime(value, '%Y%m%d').date().isoformat()
            except:
                pass
        
        # Return as string
        return value
    
    @staticmethod
    def parse_ledgers(response: str) -> List[Dict]:
        """Parse ledger data from Tally response - All 32 fields"""
        field_mapping = {
            'FLDGUID': 'guid',
            'FLDNAME': 'name',
            'FLDPARENT': 'parent',
            'FLDALIAS': 'alias',
            'FLDDESCRIPTION': 'description',
            'FLDNOTES': 'notes',
            'FLDISREVENUE': 'is_revenue',
            'FLDISDEEMEDPOSITIVE': 'is_deemedpositive',
            'FLDOPENINGBALANCE': 'opening_balance',
            'FLDCLOSINGBALANCE': 'closing_balance',
            'FLDMAILINGNAME': 'mailing_name',
            'FLDMAILINGADDRESS': 'mailing_address',
            'FLDMAILINGSTATE': 'mailing_state',
            'FLDMAILINGCOUNTRY': 'mailing_country',
            'FLDMAILINGPINCODE': 'mailing_pincode',
            'FLDEMAIL': 'email',
            'FLDMOBILE': 'mobile',
            'FLDITPAN': 'it_pan',
            'FLDGSTN': 'gstn',
            'FLDGSTREGISTRATIONTYPE': 'gst_registration_type',
            'FLDGSTSUPPLYTYPE': 'gst_supply_type',
            'FLDGSTDUTYHEAD': 'gst_duty_head',
            'FLDTAXRATE': 'tax_rate',
            'FLDBANKACCOUNTHOLDER': 'bank_account_holder',
            'FLDBANKACCOUNTNUMBER': 'bank_account_number',
            'FLDBANKIFSC': 'bank_ifsc',
            'FLDBANKSWIFT': 'bank_swift',
            'FLDBANKNAME': 'bank_name',
            'FLDBANKBRANCH': 'bank_branch',
            'FLDBILLCREDITPERIOD': 'bill_credit_period'
        }
        
        return TallyParser.parse_xml_response(response, field_mapping)
    
    @staticmethod
    def parse_groups(response: str) -> List[Dict]:
        """Parse group data from Tally response with all 9 fields"""
        field_mapping = {
            'FLDGUID': 'guid',
            'FLDNAME': 'name',
            'FLDPARENT': 'parent',
            'FLDPRIMARYGROUP': 'primary_group',
            'FLDISREVENUE': 'is_revenue',
            'FLDISDEEMEDPOSITIVE': 'is_deemedpositive',
            'FLDISRESERVED': 'is_reserved',
            'FLDAFFECTSGROSSPROFIT': 'affects_gross_profit',
            'FLDSORTPOSITION': 'sort_position'
        }
        return TallyParser.parse_xml_response(response, field_mapping)
    
    @staticmethod
    def parse_vouchers(response: str) -> List[Dict]:
        """Parse voucher data from Tally response with all 13 fields"""
        field_mapping = {
            'FLDGUID': 'guid',
            'FLDDATE': 'date',
            'FLDVOUCHERTYPE': 'voucher_type',
            'FLDVOUCHERNUMBER': 'voucher_number',
            'FLDREFERENCENUMBER': 'reference_number',
            'FLDREFERENCEDATE': 'reference_date',
            'FLDNARRATION': 'narration',
            'FLDPARTYNAME': 'party_name',
            'FLDPLACEOFSUPPLY': 'place_of_supply',
            'FLDISINVOICE': 'is_invoice',
            'FLDISACCOUNTINGVOUCHER': 'is_accounting_voucher',
            'FLDISINVENTORYVOUCHER': 'is_inventory_voucher',
            'FLDISORDERVOUCHER': 'is_order_voucher'
        }
        return TallyParser.parse_xml_response(response, field_mapping)
