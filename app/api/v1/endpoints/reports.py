"""
Report API Endpoints
Handles financial report generation
"""
from typing import Optional
from datetime import date
from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import ReportServiceDep
from app.core.logging import logger

router = APIRouter()


@router.get("/trial-balance")
async def get_trial_balance(
    service: ReportServiceDep,
    as_on_date: Optional[date] = None
):
    """
    Generate Trial Balance report
    
    - **as_on_date**: Date for the report (defaults to latest)
    """
    try:
        report = await service.generate_trial_balance(as_on_date)
        return report
    except Exception as e:
        logger.error(f"Error generating trial balance: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate trial balance: {str(e)}"
        )


@router.get("/profit-loss")
async def get_profit_loss(
    service: ReportServiceDep,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None
):
    """
    Generate Profit & Loss statement
    
    - **from_date**: Start date of the period
    - **to_date**: End date of the period
    """
    try:
        report = await service.generate_profit_loss(from_date, to_date)
        return report
    except Exception as e:
        logger.error(f"Error generating P&L: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate P&L: {str(e)}"
        )


@router.get("/balance-sheet")
async def get_balance_sheet(
    service: ReportServiceDep,
    as_on_date: Optional[date] = None
):
    """
    Generate Balance Sheet
    
    - **as_on_date**: Date for the report (defaults to latest)
    """
    try:
        report = await service.generate_balance_sheet(as_on_date)
        return report
    except Exception as e:
        logger.error(f"Error generating balance sheet: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate balance sheet: {str(e)}"
        )


@router.get("/daybook")
async def get_daybook(
    service: ReportServiceDep,
    from_date: date = Query(...),
    to_date: date = Query(...),
    ledger: Optional[str] = None
):
    """
    Generate Day Book report
    
    - **from_date**: Start date (required)
    - **to_date**: End date (required)
    - **ledger**: Filter by specific ledger (optional)
    """
    try:
        report = await service.generate_daybook(from_date, to_date, ledger)
        return report
    except Exception as e:
        logger.error(f"Error generating daybook: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate daybook: {str(e)}"
        )
