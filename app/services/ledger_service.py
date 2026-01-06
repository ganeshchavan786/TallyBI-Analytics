"""
Ledger Service
Business logic for ledger operations
"""
from typing import Optional, List
from app.repositories.ledger_repository import LedgerRepository
from app.models.ledger import LedgerListResponse, LedgerBalanceResponse


class LedgerService:
    """Service layer for ledger business logic"""
    
    def __init__(self, ledger_repo: LedgerRepository):
        self.ledger_repo = ledger_repo
    
    async def get_ledgers(
        self,
        skip: int = 0,
        limit: int = 100,
        parent: Optional[str] = None,
        search: Optional[str] = None
    ) -> LedgerListResponse:
        """Get ledgers with optional filtering"""
        if search:
            ledgers = self.ledger_repo.search_by_name(search, limit)
            total = len(ledgers)
        elif parent:
            ledgers = self.ledger_repo.get_by_parent(parent, skip, limit)
            total = len(ledgers)
        else:
            ledgers = self.ledger_repo.get_all(skip, limit)
            total = self.ledger_repo.count()
        
        return LedgerListResponse(
            ledgers=ledgers,
            total=total,
            skip=skip,
            limit=limit
        )
    
    async def get_ledger_by_guid(self, guid: str):
        """Get ledger by GUID"""
        return self.ledger_repo.get_by_guid(guid)
    
    async def get_ledger_balance(
        self,
        guid: str,
        as_on_date: Optional[str] = None
    ) -> Optional[LedgerBalanceResponse]:
        """Calculate ledger balance"""
        ledger = self.ledger_repo.get_by_guid(guid)
        if not ledger:
            return None
        
        # TODO: Implement balance calculation from trn_accounting
        # For now, return opening balance
        return LedgerBalanceResponse(
            guid=ledger['guid'],
            name=ledger['name'],
            opening_balance=ledger['opening_balance'],
            debit=0,
            credit=0,
            closing_balance=ledger['opening_balance'],
            as_on_date=as_on_date
        )
    
    async def search_by_name(self, name: str, limit: int = 50) -> List[dict]:
        """Search ledgers by name"""
        return self.ledger_repo.search_by_name(name, limit)
