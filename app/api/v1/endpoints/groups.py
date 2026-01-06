"""
Group API Endpoints
Handles account group operations
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import DatabaseDep
from app.repositories.group_repository import GroupRepository
from app.models.group import GroupResponse, GroupListResponse
from app.core.logging import logger

router = APIRouter()


@router.get("", response_model=GroupListResponse)
async def get_groups(
    db: DatabaseDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = None
):
    """
    Get list of all account groups with optional search
    
    - **skip**: Number of records to skip (pagination)
    - **limit**: Maximum number of records to return
    - **search**: Search in group names
    """
    try:
        repo = GroupRepository(db)
        
        if search:
            groups = repo.search_by_name(search, limit)
            total = len(groups)
        else:
            groups = repo.get_all(skip=skip, limit=limit)
            total = repo.count()
        
        return GroupListResponse(
            groups=groups,
            total=total,
            skip=skip,
            limit=limit
        )
    except Exception as e:
        logger.error(f"Error fetching groups: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch groups: {str(e)}"
        )


@router.get("/{name}")
async def get_group_by_name(
    name: str,
    db: DatabaseDep
):
    """
    Get group details by name
    
    - **name**: Group name
    """
    try:
        repo = GroupRepository(db)
        group = repo.get_by_name(name)
        
        if not group:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Group '{name}' not found"
            )
        
        return group
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching group {name}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch group: {str(e)}"
        )


@router.get("/{name}/ledgers")
async def get_ledgers_in_group(
    name: str,
    db: DatabaseDep
):
    """
    Get all ledgers belonging to a group
    
    - **name**: Group name
    """
    try:
        repo = GroupRepository(db)
        ledgers = repo.get_ledgers_by_group(name)
        return {"group": name, "ledgers": ledgers, "count": len(ledgers)}
    except Exception as e:
        logger.error(f"Error fetching ledgers for group {name}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch ledgers: {str(e)}"
        )
