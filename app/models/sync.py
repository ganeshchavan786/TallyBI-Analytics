"""
Sync-related Pydantic Models
"""
from typing import Optional, Literal
from datetime import date, datetime
from pydantic import BaseModel, Field


class SyncRequest(BaseModel):
    """Request model for sync operations"""
    company: Optional[str] = Field(None, description="Tally company name")
    from_date: Optional[date] = Field(None, description="Start date for sync")
    to_date: Optional[date] = Field(None, description="End date for sync")


class SyncResponse(BaseModel):
    """Response model for sync operations"""
    status: Literal["started", "completed", "failed"]
    message: str
    sync_type: Literal["full", "incremental"]
    started_at: Optional[datetime] = None


class SyncStatusResponse(BaseModel):
    """Response model for sync status"""
    is_running: bool
    current_operation: Optional[str] = None
    progress_percentage: Optional[float] = None
    last_sync_at: Optional[datetime] = None
    last_sync_status: Optional[str] = None
