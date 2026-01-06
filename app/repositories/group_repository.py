"""
Group Repository
Data access layer for group operations
"""
from typing import Optional, List
from sqlalchemy import text
from sqlalchemy.orm import Session


class GroupRepository:
    """Repository for group data access"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def count(self) -> int:
        """Count total groups"""
        query = text("SELECT COUNT(*) as count FROM mst_group")
        result = self.db.execute(query).first()
        return result.count if result else 0
    
    def get_by_guid(self, guid: str) -> Optional[dict]:
        """Get group by GUID with all 9 fields"""
        query = text("""
            SELECT guid, name, parent, primary_group,
                   is_revenue, is_deemedpositive, is_reserved,
                   affects_gross_profit, sort_position
            FROM mst_group
            WHERE guid = :guid
        """)
        result = self.db.execute(query, {"guid": guid}).first()
        return dict(result._mapping) if result else None
    
    def search_by_name(self, name: str, limit: int = 50) -> List[dict]:
        """Search groups by name with all 9 fields"""
        query = text("""
            SELECT guid, name, parent, primary_group,
                   is_revenue, is_deemedpositive, is_reserved,
                   affects_gross_profit, sort_position
            FROM mst_group
            WHERE name LIKE :name
            ORDER BY name
            LIMIT :limit
        """)
        result = self.db.execute(query, {"name": f"%{name}%", "limit": limit})
        return [dict(row._mapping) for row in result]
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[dict]:
        """Get all groups with all 9 fields"""
        query = text("""
            SELECT guid, name, parent, primary_group,
                   is_revenue, is_deemedpositive, is_reserved,
                   affects_gross_profit, sort_position
            FROM mst_group
            ORDER BY name
            LIMIT :limit OFFSET :skip
        """)
        result = self.db.execute(query, {"skip": skip, "limit": limit})
        return [dict(row._mapping) for row in result]
    
    def get_by_name(self, name: str) -> Optional[dict]:
        """Get group by name with all 9 fields"""
        query = text("""
            SELECT guid, name, parent, primary_group,
                   is_revenue, is_deemedpositive, is_reserved,
                   affects_gross_profit, sort_position
            FROM mst_group
            WHERE name = :name
        """)
        result = self.db.execute(query, {"name": name}).first()
        return dict(result._mapping) if result else None
    
    def get_ledgers_by_group(self, group_name: str) -> List[dict]:
        """Get all ledgers in a group"""
        query = text("""
            SELECT guid, name, opening_balance
            FROM mst_ledger
            WHERE parent = :group_name
            ORDER BY name
        """)
        result = self.db.execute(query, {"group_name": group_name})
        return [dict(row._mapping) for row in result]
