"""
Voucher Repository
Data access layer for voucher operations
"""
from typing import Optional, List
from datetime import date
from sqlalchemy import text
from sqlalchemy.orm import Session


class VoucherRepository:
    """Repository for voucher data access"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        voucher_type: Optional[str] = None,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None
    ) -> List[dict]:
        """Get all vouchers with optional filters"""
        conditions = []
        params = {"skip": skip, "limit": limit}
        
        if voucher_type:
            conditions.append("voucher_type = :voucher_type")
            params["voucher_type"] = voucher_type
        
        if from_date:
            conditions.append("date >= :from_date")
            params["from_date"] = from_date.isoformat()
        
        if to_date:
            conditions.append("date <= :to_date")
            params["to_date"] = to_date.isoformat()
        
        where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
        
        query = text(f"""
            SELECT guid, date, voucher_type, voucher_number,
                   reference_number, reference_date, narration,
                   party_name, place_of_supply,
                   is_invoice, is_accounting_voucher,
                   is_inventory_voucher, is_order_voucher
            FROM trn_voucher
            {where_clause}
            ORDER BY date DESC, voucher_number
            LIMIT :limit OFFSET :skip
        """)
        
        result = self.db.execute(query, params)
        return [dict(row._mapping) for row in result]
    
    def get_by_guid(self, guid: str) -> Optional[dict]:
        """Get voucher by GUID with all 13 fields"""
        query = text("""
            SELECT guid, date, voucher_type, voucher_number,
                   reference_number, reference_date, narration,
                   party_name, place_of_supply,
                   is_invoice, is_accounting_voucher,
                   is_inventory_voucher, is_order_voucher
            FROM trn_voucher
            WHERE guid = :guid
        """)
        result = self.db.execute(query, {"guid": guid}).first()
        return dict(result._mapping) if result else None
    
    def count(
        self,
        voucher_type: Optional[str] = None,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None
    ) -> int:
        """Count vouchers with filters"""
        conditions = []
        params = {}
        
        if voucher_type:
            conditions.append("voucher_type = :voucher_type")
            params["voucher_type"] = voucher_type
        
        if from_date:
            conditions.append("date >= :from_date")
            params["from_date"] = from_date.isoformat()
        
        if to_date:
            conditions.append("date <= :to_date")
            params["to_date"] = to_date.isoformat()
        
        where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
        
        query = text(f"SELECT COUNT(*) as count FROM trn_voucher {where_clause}")
        result = self.db.execute(query, params).first()
        return result.count if result else 0
    
    def search_by_number(self, voucher_number: str, limit: int = 50) -> List[dict]:
        """Search vouchers by voucher number with all 13 fields"""
        query = text("""
            SELECT guid, date, voucher_type, voucher_number,
                   reference_number, reference_date, narration,
                   party_name, place_of_supply,
                   is_invoice, is_accounting_voucher,
                   is_inventory_voucher, is_order_voucher
            FROM trn_voucher
            WHERE voucher_number LIKE :voucher_number
            ORDER BY date DESC
            LIMIT :limit
        """)
        result = self.db.execute(query, {"voucher_number": f"%{voucher_number}%", "limit": limit})
        return [dict(row._mapping) for row in result]
    
    def get_voucher_types(self) -> List[str]:
        """Get list of distinct voucher types"""
        query = text("""
            SELECT DISTINCT voucher_type
            FROM trn_voucher
            WHERE voucher_type IS NOT NULL AND voucher_type != ''
            ORDER BY voucher_type
        """)
        result = self.db.execute(query)
        return [row.voucher_type for row in result]
    
    def get_with_entries(self, guid: str) -> Optional[dict]:
        """Get voucher with all entries (ledger, inventory, bill, bank)"""
        # Get voucher header
        voucher_query = text("""
            SELECT guid, date, voucher_type, voucher_number,
                   reference_number, reference_date, narration,
                   party_name, place_of_supply,
                   is_invoice, is_accounting_voucher,
                   is_inventory_voucher, is_order_voucher
            FROM trn_voucher
            WHERE guid = :guid
        """)
        voucher_result = self.db.execute(voucher_query, {"guid": guid}).first()
        
        if not voucher_result:
            return None
        
        voucher = dict(voucher_result._mapping)
        
        # Get ledger entries
        entries_query = text("""
            SELECT ledger, amount, amount_forex, currency
            FROM trn_accounting
            WHERE guid = :guid
            ORDER BY amount
        """)
        entries_result = self.db.execute(entries_query, {"guid": guid})
        entries = [dict(row._mapping) for row in entries_result]
        
        # Get inventory entries
        inventory_query = text("""
            SELECT item, quantity, rate, amount, 
                   additional_amount, discount_amount, godown,
                   tracking_number, order_number, order_duedate
            FROM trn_inventory
            WHERE guid = :guid
            ORDER BY item
        """)
        inventory_result = self.db.execute(inventory_query, {"guid": guid})
        inventory = [dict(row._mapping) for row in inventory_result]
        
        # Get bill entries
        bill_query = text("""
            SELECT ledger, name, amount, billtype, bill_credit_period
            FROM trn_bill
            WHERE guid = :guid
            ORDER BY name
        """)
        bill_result = self.db.execute(bill_query, {"guid": guid})
        bills = [dict(row._mapping) for row in bill_result]
        
        # Get bank entries
        bank_query = text("""
            SELECT ledger, transaction_type, instrument_date,
                   instrument_number, bank_name, amount, bankers_date
            FROM trn_bank
            WHERE guid = :guid
            ORDER BY instrument_date
        """)
        bank_result = self.db.execute(bank_query, {"guid": guid})
        bank = [dict(row._mapping) for row in bank_result]
        
        # Calculate totals
        total_dr = sum(abs(e['amount']) for e in entries if e['amount'] < 0)
        total_cr = sum(abs(e['amount']) for e in entries if e['amount'] >= 0)
        
        return {
            "voucher": voucher,
            "entries": entries,
            "inventory": inventory,
            "bills": bills,
            "bank": bank,
            "total_dr": total_dr,
            "total_cr": total_cr
        }
