"""
Voucher Service
Business logic for voucher operations
"""
from typing import Optional
from datetime import date
from app.repositories.voucher_repository import VoucherRepository
from app.models.voucher import VoucherListResponse


class VoucherService:
    """Service layer for voucher business logic"""
    
    def __init__(self, voucher_repo: VoucherRepository):
        self.voucher_repo = voucher_repo
    
    async def get_vouchers(
        self,
        skip: int = 0,
        limit: int = 100,
        voucher_type: Optional[str] = None,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None,
        ledger: Optional[str] = None
    ) -> VoucherListResponse:
        """Get vouchers with filtering"""
        vouchers = self.voucher_repo.get_all(
            skip=skip,
            limit=limit,
            voucher_type=voucher_type,
            from_date=from_date,
            to_date=to_date
        )
        
        total = self.voucher_repo.count(
            voucher_type=voucher_type,
            from_date=from_date,
            to_date=to_date
        )
        
        return VoucherListResponse(
            vouchers=vouchers,
            total=total,
            skip=skip,
            limit=limit
        )
    
    async def get_voucher_by_guid(self, guid: str):
        """Get voucher by GUID"""
        return self.voucher_repo.get_by_guid(guid)
    
    async def get_voucher_with_entries(self, guid: str):
        """Get voucher with ledger entries"""
        return self.voucher_repo.get_with_entries(guid)
    
    async def get_summary_by_type(
        self,
        from_date: Optional[date] = None,
        to_date: Optional[date] = None
    ):
        """Get voucher summary grouped by type"""
        # TODO: Implement summary aggregation
        return {"message": "Summary not yet implemented"}
