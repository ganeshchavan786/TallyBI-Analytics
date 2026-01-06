"""
Ledger Repository
Data access layer for ledger operations
"""
from typing import Optional, List
from sqlalchemy import text
from sqlalchemy.orm import Session


class LedgerRepository:
    """Repository for ledger data access"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[dict]:
        """Get all ledgers with all 30 fields"""
        query = text("""
            SELECT guid, name, parent, alias, description, notes,
                   is_revenue, is_deemedpositive, opening_balance, closing_balance,
                   mailing_name, mailing_address, mailing_state, mailing_country, mailing_pincode,
                   email, mobile, it_pan, gstn,
                   gst_registration_type, gst_supply_type, gst_duty_head, tax_rate,
                   bank_account_holder, bank_account_number, bank_ifsc, bank_swift,
                   bank_name, bank_branch, bill_credit_period
            FROM mst_ledger
            ORDER BY name
            LIMIT :limit OFFSET :skip
        """)
        result = self.db.execute(query, {"skip": skip, "limit": limit})
        return [dict(row._mapping) for row in result]
    
    def get_by_guid(self, guid: str) -> Optional[dict]:
        """Get ledger by GUID with all 30 fields"""
        query = text("""
            SELECT guid, name, parent, alias, description, notes,
                   is_revenue, is_deemedpositive, opening_balance, closing_balance,
                   mailing_name, mailing_address, mailing_state, mailing_country, mailing_pincode,
                   email, mobile, it_pan, gstn,
                   gst_registration_type, gst_supply_type, gst_duty_head, tax_rate,
                   bank_account_holder, bank_account_number, bank_ifsc, bank_swift,
                   bank_name, bank_branch, bill_credit_period
            FROM mst_ledger
            WHERE guid = :guid
        """)
        result = self.db.execute(query, {"guid": guid}).first()
        return dict(result._mapping) if result else None
    
    def search_by_name(self, name: str, limit: int = 50) -> List[dict]:
        """Search ledgers by name with all 30 fields"""
        query = text("""
            SELECT guid, name, parent, alias, description, notes,
                   is_revenue, is_deemedpositive, opening_balance, closing_balance,
                   mailing_name, mailing_address, mailing_state, mailing_country, mailing_pincode,
                   email, mobile, it_pan, gstn,
                   gst_registration_type, gst_supply_type, gst_duty_head, tax_rate,
                   bank_account_holder, bank_account_number, bank_ifsc, bank_swift,
                   bank_name, bank_branch, bill_credit_period
            FROM mst_ledger
            WHERE name LIKE :name
            ORDER BY name
            LIMIT :limit
        """)
        result = self.db.execute(query, {"name": f"%{name}%", "limit": limit})
        return [dict(row._mapping) for row in result]
    
    def get_by_parent(self, parent: str, skip: int = 0, limit: int = 100) -> List[dict]:
        """Get ledgers by parent group with all 30 fields"""
        query = text("""
            SELECT guid, name, parent, alias, description, notes,
                   is_revenue, is_deemedpositive, opening_balance, closing_balance,
                   mailing_name, mailing_address, mailing_state, mailing_country, mailing_pincode,
                   email, mobile, it_pan, gstn,
                   gst_registration_type, gst_supply_type, gst_duty_head, tax_rate,
                   bank_account_holder, bank_account_number, bank_ifsc, bank_swift,
                   bank_name, bank_branch, bill_credit_period
            FROM mst_ledger
            WHERE parent = :parent
            ORDER BY name
            LIMIT :limit OFFSET :skip
        """)
        result = self.db.execute(query, {"parent": parent, "skip": skip, "limit": limit})
        return [dict(row._mapping) for row in result]
    
    def count(self) -> int:
        """Count total ledgers"""
        query = text("SELECT COUNT(*) as count FROM mst_ledger")
        result = self.db.execute(query).first()
        return result.count if result else 0
