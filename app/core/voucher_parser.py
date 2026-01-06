"""
Voucher Parser - Parse vouchers with ledger entries
"""
import re
from typing import List, Dict, Tuple


class VoucherParser:
    """Parse voucher XML with ledger entries"""
    
    @staticmethod
    def parse_vouchers_with_entries(response: str) -> Tuple[List[Dict], List[Dict], List[Dict], List[Dict], List[Dict]]:
        """
        Parse vouchers with all their entries from Tally XML response
        
        Returns:
            Tuple of (vouchers, ledger_entries, inventory_entries, bill_entries, bank_entries)
            - vouchers: List of voucher headers
            - ledger_entries: List of ledger entries with voucher guid
            - inventory_entries: List of inventory entries with voucher guid
            - bill_entries: List of bill allocations with voucher guid
            - bank_entries: List of bank allocations with voucher guid
        """
        if not response or response.strip() == '':
            return [], [], [], [], []
        
        vouchers = []
        all_ledger_entries = []
        all_inventory_entries = []
        all_bill_entries = []
        all_bank_entries = []
        
        # Find all <VOUCHER ...> blocks (with attributes)
        # Collection response has: <VOUCHER REMOTEID="..." VCHTYPE="...">
        voucher_pattern = r'<VOUCHER[^>]*>(.*?)</VOUCHER>'
        voucher_matches = re.findall(voucher_pattern, response, re.DOTALL)
        
        for voucher_xml in voucher_matches:
            try:
                # Extract voucher header fields
                voucher = VoucherParser._extract_voucher_header(voucher_xml)
                
                if voucher and voucher.get('guid'):
                    vouchers.append(voucher)
                    
                    # Extract all types of entries for this voucher
                    ledger_entries = VoucherParser._extract_ledger_entries(voucher_xml, voucher['guid'])
                    all_ledger_entries.extend(ledger_entries)
                    
                    inventory_entries = VoucherParser._extract_inventory_entries(voucher_xml, voucher['guid'])
                    all_inventory_entries.extend(inventory_entries)
                    
                    bill_entries = VoucherParser._extract_bill_entries(voucher_xml, voucher['guid'])
                    all_bill_entries.extend(bill_entries)
                    
                    bank_entries = VoucherParser._extract_bank_entries(voucher_xml, voucher['guid'])
                    all_bank_entries.extend(bank_entries)
                    
            except Exception as e:
                print(f"Error parsing voucher: {e}")
                continue
        
        return vouchers, all_ledger_entries, all_inventory_entries, all_bill_entries, all_bank_entries
    
    @staticmethod
    def _extract_voucher_header(voucher_xml: str) -> Dict:
        """Extract voucher header fields"""
        voucher = {}
        
        # Field mappings
        fields = {
            'GUID': 'guid',
            'DATE': 'date',
            'VOUCHERTYPENAME': 'voucher_type',
            'VOUCHERNUMBER': 'voucher_number',
            'REFERENCE': 'reference_number',
            'REFERENCEDATE': 'reference_date',
            'NARRATION': 'narration',
            'PARTYLEDGERNAME': 'party_name',
            'PLACEOFSUPPLY': 'place_of_supply',
            'ISINVOICE': 'is_invoice',
            'ISACCOUNTINGVOUCHER': 'is_accounting_voucher',
            'ISINVENTORYVOUCHER': 'is_inventory_voucher',
            'ISORDERVOUCHER': 'is_order_voucher'
        }
        
        for xml_tag, db_field in fields.items():
            pattern = f'<{xml_tag}>(.*?)</{xml_tag}>'
            match = re.search(pattern, voucher_xml, re.DOTALL)
            
            if match:
                value = match.group(1).strip()
                
                # Convert Yes/No to boolean
                if db_field.startswith('is_'):
                    voucher[db_field] = value.lower() == 'yes' if value else None
                else:
                    voucher[db_field] = value if value else ''
            else:
                voucher[db_field] = '' if not db_field.startswith('is_') else None
        
        return voucher
    
    @staticmethod
    def _extract_ledger_entries(voucher_xml: str, voucher_guid: str) -> List[Dict]:
        """Extract ledger entries from voucher XML"""
        entries = []
        
        # Find all ALLLEDGERENTRIES.LIST blocks
        entry_pattern = r'<ALLLEDGERENTRIES\.LIST>(.*?)</ALLLEDGERENTRIES\.LIST>'
        entry_matches = re.findall(entry_pattern, voucher_xml, re.DOTALL)
        
        for entry_xml in entry_matches:
            try:
                # Extract ledger name
                ledger_match = re.search(r'<LEDGERNAME>(.*?)</LEDGERNAME>', entry_xml, re.DOTALL)
                if not ledger_match:
                    continue
                
                ledger_name = ledger_match.group(1).strip()
                if not ledger_name:
                    continue
                
                # Extract amount
                amount_match = re.search(r'<AMOUNT>(.*?)</AMOUNT>', entry_xml, re.DOTALL)
                amount = 0.0
                if amount_match:
                    amount_str = amount_match.group(1).strip()
                    try:
                        amount = float(amount_str) if amount_str else 0.0
                    except:
                        amount = 0.0
                
                # Extract currency (optional)
                currency_match = re.search(r'<CURRENCY>(.*?)</CURRENCY>', entry_xml, re.DOTALL)
                currency = currency_match.group(1).strip() if currency_match else ''
                
                # Extract forex amount (optional)
                forex_match = re.search(r'<AMOUNT FOREX>(.*?)</AMOUNT>', entry_xml, re.DOTALL)
                amount_forex = 0.0
                if forex_match:
                    forex_str = forex_match.group(1).strip()
                    try:
                        amount_forex = float(forex_str) if forex_str else 0.0
                    except:
                        amount_forex = 0.0
                
                entry = {
                    'guid': voucher_guid,
                    'ledger': ledger_name,
                    'amount': amount,
                    'amount_forex': amount_forex,
                    'currency': currency
                }
                
                entries.append(entry)
                
            except Exception as e:
                print(f"Error parsing ledger entry: {e}")
                continue
        
        return entries
    
    @staticmethod
    def _extract_inventory_entries(voucher_xml: str, voucher_guid: str) -> List[Dict]:
        """Extract inventory entries from voucher XML"""
        entries = []
        
        entry_pattern = r'<ALLINVENTORYENTRIES\.LIST>(.*?)</ALLINVENTORYENTRIES\.LIST>'
        entry_matches = re.findall(entry_pattern, voucher_xml, re.DOTALL)
        
        for entry_xml in entry_matches:
            try:
                # Extract item name
                item_match = re.search(r'<STOCKITEMNAME>(.*?)</STOCKITEMNAME>', entry_xml, re.DOTALL)
                if not item_match:
                    continue
                
                item_name = item_match.group(1).strip()
                if not item_name:
                    continue
                
                # Extract quantity
                qty_match = re.search(r'<ACTUALQTY[^>]*>(.*?)</ACTUALQTY>', entry_xml, re.DOTALL)
                quantity = 0.0
                if qty_match:
                    qty_str = qty_match.group(1).strip().split()[0]  # Remove unit
                    try:
                        quantity = float(qty_str) if qty_str else 0.0
                    except:
                        quantity = 0.0
                
                # Extract rate
                rate_match = re.search(r'<RATE[^>]*>(.*?)</RATE>', entry_xml, re.DOTALL)
                rate = 0.0
                if rate_match:
                    rate_str = rate_match.group(1).strip().split('/')[0]  # Remove per unit
                    try:
                        rate = float(rate_str) if rate_str else 0.0
                    except:
                        rate = 0.0
                
                # Extract amount
                amount_match = re.search(r'<AMOUNT>(.*?)</AMOUNT>', entry_xml, re.DOTALL)
                amount = 0.0
                if amount_match:
                    amount_str = amount_match.group(1).strip()
                    try:
                        amount = float(amount_str) if amount_str else 0.0
                    except:
                        amount = 0.0
                
                # Extract godown (optional)
                godown_match = re.search(r'<GODOWNNAME>(.*?)</GODOWNNAME>', entry_xml, re.DOTALL)
                godown = godown_match.group(1).strip() if godown_match else ''
                
                # Extract tracking number (optional)
                tracking_match = re.search(r'<TRACKINGNUMBER>(.*?)</TRACKINGNUMBER>', entry_xml, re.DOTALL)
                tracking_number = tracking_match.group(1).strip() if tracking_match else ''
                
                entry = {
                    'guid': voucher_guid,
                    'item': item_name,
                    'quantity': quantity,
                    'rate': rate,
                    'amount': amount,
                    'additional_amount': 0.0,  # Can be extracted if needed
                    'discount_amount': 0.0,    # Can be extracted if needed
                    'godown': godown,
                    'tracking_number': tracking_number,
                    'order_number': '',        # Can be extracted if needed
                    'order_duedate': None      # Can be extracted if needed
                }
                
                entries.append(entry)
                
            except Exception as e:
                print(f"Error parsing inventory entry: {e}")
                continue
        
        return entries
    
    @staticmethod
    def _extract_bill_entries(voucher_xml: str, voucher_guid: str) -> List[Dict]:
        """Extract bill allocations from voucher XML"""
        entries = []
        
        entry_pattern = r'<BILLALLOCATIONS\.LIST>(.*?)</BILLALLOCATIONS\.LIST>'
        entry_matches = re.findall(entry_pattern, voucher_xml, re.DOTALL)
        
        for entry_xml in entry_matches:
            try:
                # Extract bill name
                name_match = re.search(r'<NAME>(.*?)</NAME>', entry_xml, re.DOTALL)
                if not name_match:
                    continue
                
                bill_name = name_match.group(1).strip()
                if not bill_name:
                    continue
                
                # Extract ledger name
                ledger_match = re.search(r'<LEDGERNAME>(.*?)</LEDGERNAME>', entry_xml, re.DOTALL)
                ledger = ledger_match.group(1).strip() if ledger_match else ''
                
                # Extract amount
                amount_match = re.search(r'<AMOUNT>(.*?)</AMOUNT>', entry_xml, re.DOTALL)
                amount = 0.0
                if amount_match:
                    amount_str = amount_match.group(1).strip()
                    try:
                        amount = float(amount_str) if amount_str else 0.0
                    except:
                        amount = 0.0
                
                # Extract bill type
                billtype_match = re.search(r'<BILLTYPE>(.*?)</BILLTYPE>', entry_xml, re.DOTALL)
                billtype = billtype_match.group(1).strip() if billtype_match else ''
                
                # Extract credit period
                credit_match = re.search(r'<BILLCREDITPERIOD>(.*?)</BILLCREDITPERIOD>', entry_xml, re.DOTALL)
                credit_period = 0
                if credit_match:
                    try:
                        credit_period = int(credit_match.group(1).strip())
                    except:
                        credit_period = 0
                
                entry = {
                    'guid': voucher_guid,
                    'ledger': ledger,
                    'name': bill_name,
                    'amount': amount,
                    'billtype': billtype,
                    'bill_credit_period': credit_period
                }
                
                entries.append(entry)
                
            except Exception as e:
                print(f"Error parsing bill entry: {e}")
                continue
        
        return entries
    
    @staticmethod
    def _extract_bank_entries(voucher_xml: str, voucher_guid: str) -> List[Dict]:
        """Extract bank allocations from voucher XML"""
        entries = []
        
        entry_pattern = r'<BANKALLOCATIONS\.LIST>(.*?)</BANKALLOCATIONS\.LIST>'
        entry_matches = re.findall(entry_pattern, voucher_xml, re.DOTALL)
        
        for entry_xml in entry_matches:
            try:
                # Extract ledger name
                ledger_match = re.search(r'<LEDGERNAME>(.*?)</LEDGERNAME>', entry_xml, re.DOTALL)
                ledger = ledger_match.group(1).strip() if ledger_match else ''
                
                # Extract transaction type
                trans_match = re.search(r'<TRANSACTIONTYPE>(.*?)</TRANSACTIONTYPE>', entry_xml, re.DOTALL)
                transaction_type = trans_match.group(1).strip() if trans_match else ''
                
                # Extract instrument date
                inst_date_match = re.search(r'<INSTRUMENTDATE>(.*?)</INSTRUMENTDATE>', entry_xml, re.DOTALL)
                instrument_date = inst_date_match.group(1).strip() if inst_date_match else None
                
                # Extract instrument number
                inst_num_match = re.search(r'<INSTRUMENTNUMBER>(.*?)</INSTRUMENTNUMBER>', entry_xml, re.DOTALL)
                instrument_number = inst_num_match.group(1).strip() if inst_num_match else ''
                
                # Extract bank name
                bank_match = re.search(r'<BANKNAME>(.*?)</BANKNAME>', entry_xml, re.DOTALL)
                bank_name = bank_match.group(1).strip() if bank_match else ''
                
                # Extract amount
                amount_match = re.search(r'<AMOUNT>(.*?)</AMOUNT>', entry_xml, re.DOTALL)
                amount = 0.0
                if amount_match:
                    amount_str = amount_match.group(1).strip()
                    try:
                        amount = float(amount_str) if amount_str else 0.0
                    except:
                        amount = 0.0
                
                # Extract bankers date (optional)
                bankers_date_match = re.search(r'<BANKERSDATE>(.*?)</BANKERSDATE>', entry_xml, re.DOTALL)
                bankers_date = bankers_date_match.group(1).strip() if bankers_date_match else None
                
                entry = {
                    'guid': voucher_guid,
                    'ledger': ledger,
                    'transaction_type': transaction_type,
                    'instrument_date': instrument_date,
                    'instrument_number': instrument_number,
                    'bank_name': bank_name,
                    'amount': amount,
                    'bankers_date': bankers_date
                }
                
                entries.append(entry)
                
            except Exception as e:
                print(f"Error parsing bank entry: {e}")
                continue
        
        return entries
