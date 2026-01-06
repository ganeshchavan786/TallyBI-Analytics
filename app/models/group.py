"""
Group Pydantic Models
"""
from typing import Optional, List
from pydantic import BaseModel


class GroupBase(BaseModel):
    """Base group model with all 9 fields"""
    guid: str
    name: str
    parent: Optional[str] = None
    primary_group: Optional[str] = None
    is_revenue: Optional[bool] = None
    is_deemedpositive: Optional[bool] = None
    is_reserved: Optional[bool] = None
    affects_gross_profit: Optional[bool] = None
    sort_position: Optional[int] = None


class GroupResponse(GroupBase):
    """Response model for single group"""
    
    class Config:
        from_attributes = True


class GroupListResponse(BaseModel):
    """Response model for group list"""
    groups: List[GroupResponse]
    total: int
    skip: int
    limit: int
