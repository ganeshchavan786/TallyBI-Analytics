"""
Sync API Endpoints
Handles Tally data synchronization operations
"""
from typing import Optional
from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from pydantic import BaseModel

from app.api.deps import TallySyncServiceDep
from app.models.sync import SyncRequest, SyncResponse, SyncStatusResponse
from app.core.logging import logger

router = APIRouter()


@router.post("/full", response_model=SyncResponse, status_code=status.HTTP_202_ACCEPTED)
async def full_sync(
    request: SyncRequest,
    background_tasks: BackgroundTasks,
    service: TallySyncServiceDep
):
    """
    Trigger full data synchronization from Tally
    
    - **company**: Tally company name (optional, uses active if not specified)
    - **from_date**: Start date (YYYY-MM-DD format)
    - **to_date**: End date (YYYY-MM-DD format)
    """
    try:
        logger.info(f"Full sync requested for company: {request.company or 'Active'}")
        
        # Start sync in background
        background_tasks.add_task(
            service.full_sync,
            company=request.company,
            from_date=request.from_date,
            to_date=request.to_date
        )
        
        return SyncResponse(
            status="started",
            message="Full sync initiated in background",
            sync_type="full"
        )
    except Exception as e:
        logger.error(f"Error starting full sync: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start sync: {str(e)}"
        )


@router.post("/incremental", response_model=SyncResponse, status_code=status.HTTP_202_ACCEPTED)
async def incremental_sync(
    request: SyncRequest,
    background_tasks: BackgroundTasks,
    service: TallySyncServiceDep
):
    """
    Trigger incremental data synchronization from Tally
    
    Only syncs data that has changed since last sync (based on AlterID)
    """
    try:
        if not request.company:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Company name is required for incremental sync"
            )
        
        logger.info(f"Incremental sync requested for company: {request.company}")
        
        # Start sync in background
        background_tasks.add_task(
            service.incremental_sync,
            company=request.company
        )
        
        return SyncResponse(
            status="started",
            message="Incremental sync initiated in background",
            sync_type="incremental"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting incremental sync: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start sync: {str(e)}"
        )


@router.get("/status", response_model=SyncStatusResponse)
async def get_sync_status(service: TallySyncServiceDep):
    """
    Get current synchronization status
    
    Returns information about ongoing or last completed sync
    """
    try:
        status_info = await service.get_sync_status()
        return status_info
    except Exception as e:
        logger.error(f"Error getting sync status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sync status: {str(e)}"
        )


@router.get("/history")
async def get_sync_history(
    service: TallySyncServiceDep,
    limit: int = 10
):
    """
    Get synchronization history
    
    - **limit**: Number of recent sync records to return (default: 10)
    """
    try:
        history = await service.get_sync_history(limit=limit)
        return history
    except Exception as e:
        logger.error(f"Error getting sync history: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get sync history: {str(e)}"
        )


@router.get("/tally-status")
async def check_tally_connection(
    service: TallySyncServiceDep
):
    """
    Check Tally XML Server connectivity
    
    Verifies if Tally is running and XML Server is accessible
    """
    try:
        is_connected = await service.check_tally_connection()
        
        if is_connected:
            return {
                "status": "connected",
                "message": "Tally XML Server is accessible"
            }
        else:
            return {
                "status": "disconnected",
                "message": "Cannot connect to Tally XML Server"
            }
    except Exception as e:
        logger.error(f"Error checking Tally connection: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check Tally connection: {str(e)}"
        )
