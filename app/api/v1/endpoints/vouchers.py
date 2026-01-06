"""
Voucher API Endpoints
Handles voucher-related operations
"""
from typing import Optional
from datetime import date
from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import VoucherServiceDep
from app.models.voucher import VoucherResponse, VoucherListResponse
from app.core.logging import logger

router = APIRouter()


@router.get("", response_model=VoucherListResponse)
async def get_vouchers(
    service: VoucherServiceDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    voucher_type: Optional[str] = None,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
    ledger: Optional[str] = None
):
    """
    Get list of vouchers with optional filtering
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    - **voucher_type**: Filter by voucher type (e.g., Sales, Purchase)
    - **from_date**: Start date filter
    - **to_date**: End date filter
    - **ledger**: Filter by ledger name
    """
    try:
        vouchers = await service.get_vouchers(
            skip=skip,
            limit=limit,
            voucher_type=voucher_type,
            from_date=from_date,
            to_date=to_date,
            ledger=ledger
        )
        return vouchers
    except Exception as e:
        logger.error(f"Error fetching vouchers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch vouchers: {str(e)}"
        )


@router.get("/{guid}", response_model=VoucherResponse)
async def get_voucher_by_guid(
    guid: str,
    service: VoucherServiceDep
):
    """
    Get voucher details by GUID
    
    - **guid**: Unique identifier of the voucher
    """
    try:
        voucher = await service.get_voucher_by_guid(guid)
        
        if not voucher:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Voucher with GUID {guid} not found"
            )
        
        return voucher
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching voucher {guid}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch voucher: {str(e)}"
        )


@router.get("/{guid}/details")
async def get_voucher_details(
    guid: str,
    service: VoucherServiceDep
):
    """
    Get voucher with ledger entries (transaction view)
    
    - **guid**: Unique identifier of the voucher
    
    Returns voucher header, ledger entries, and Dr/Cr totals
    """
    try:
        details = await service.get_voucher_with_entries(guid)
        
        if not details:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Voucher with GUID {guid} not found"
            )
        
        return details
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching voucher details {guid}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch voucher details: {str(e)}"
        )


@router.get("/summary/by-type")
async def get_voucher_summary(
    service: VoucherServiceDep,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None
):
    """
    Get voucher summary grouped by type
    
    - **from_date**: Start date filter
    - **to_date**: End date filter
    """
    try:
        summary = await service.get_summary_by_type(from_date, to_date)
        return summary
    except Exception as e:
        logger.error(f"Error generating voucher summary: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate summary: {str(e)}"
        )
