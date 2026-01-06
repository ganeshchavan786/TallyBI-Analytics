"""
Ledger API Endpoints
Handles ledger-related operations
"""
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import LedgerServiceDep
from app.models.ledger import LedgerResponse, LedgerListResponse, LedgerBalanceResponse
from app.core.logging import logger

router = APIRouter()


@router.get("", response_model=LedgerListResponse)
async def get_ledgers(
    service: LedgerServiceDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    parent: Optional[str] = None,
    search: Optional[str] = None
):
    """
    Get list of ledgers with optional filtering
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    - **parent**: Filter by parent group name
    - **search**: Search in ledger names
    """
    try:
        ledgers = await service.get_ledgers(
            skip=skip,
            limit=limit,
            parent=parent,
            search=search
        )
        return ledgers
    except Exception as e:
        logger.error(f"Error fetching ledgers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch ledgers: {str(e)}"
        )


@router.get("/{guid}", response_model=LedgerResponse)
async def get_ledger_by_guid(
    guid: str,
    service: LedgerServiceDep
):
    """
    Get ledger details by GUID
    
    - **guid**: Unique identifier of the ledger
    """
    try:
        ledger = await service.get_ledger_by_guid(guid)
        
        if not ledger:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ledger with GUID {guid} not found"
            )
        
        return ledger
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching ledger {guid}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch ledger: {str(e)}"
        )


@router.get("/{guid}/balance", response_model=LedgerBalanceResponse)
async def get_ledger_balance(
    guid: str,
    service: LedgerServiceDep,
    as_on_date: Optional[str] = None
):
    """
    Get ledger balance as on a specific date
    
    - **guid**: Unique identifier of the ledger
    - **as_on_date**: Date for balance calculation (YYYY-MM-DD format)
    """
    try:
        balance = await service.get_ledger_balance(guid, as_on_date)
        
        if balance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ledger with GUID {guid} not found"
            )
        
        return balance
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error calculating balance for ledger {guid}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to calculate balance: {str(e)}"
        )


@router.get("/search/by-name")
async def search_ledgers_by_name(
    service: LedgerServiceDep,
    name: str = Query(..., min_length=1),
    limit: int = Query(50, ge=1, le=500)
):
    """
    Search ledgers by name (fuzzy search)
    
    - **name**: Search term
    - **limit**: Maximum number of results
    """
    try:
        results = await service.search_by_name(name, limit)
        return {"results": results, "count": len(results)}
    except Exception as e:
        logger.error(f"Error searching ledgers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search failed: {str(e)}"
        )
