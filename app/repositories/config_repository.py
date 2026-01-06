"""
Config Repository
Data access layer for configuration storage
"""
from typing import Optional
from sqlalchemy import text
from sqlalchemy.orm import Session


class ConfigRepository:
    """Repository for config data access"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_value(self, name: str) -> Optional[str]:
        """Get config value by name"""
        query = text("SELECT value FROM config WHERE name = :name")
        result = self.db.execute(query, {"name": name}).first()
        return result.value if result else None
    
    def set_value(self, name: str, value: str) -> None:
        """Set config value"""
        # Check if exists
        existing = self.get_value(name)
        
        if existing:
            # Update
            query = text("UPDATE config SET value = :value WHERE name = :name")
        else:
            # Insert
            query = text("INSERT INTO config (name, value) VALUES (:name, :value)")
        
        self.db.execute(query, {"name": name, "value": value})
        self.db.commit()
    
    def get_last_alter_id(self, alter_type: str) -> int:
        """Get last synced AlterID"""
        name = f"Last AlterID {alter_type}"
        value = self.get_value(name)
        return int(value) if value else 0
    
    def set_last_alter_id(self, alter_type: str, alter_id: int) -> None:
        """Set last synced AlterID"""
        name = f"Last AlterID {alter_type}"
        self.set_value(name, str(alter_id))
