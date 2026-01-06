"""
API V1 Router
Aggregates all API endpoints
"""
from fastapi import APIRouter

from app.api.v1.endpoints import sync, ledgers, vouchers, groups, reports

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(sync.router, prefix="/sync", tags=["Sync"])
api_router.include_router(ledgers.router, prefix="/ledgers", tags=["Ledgers"])
api_router.include_router(vouchers.router, prefix="/vouchers", tags=["Vouchers"])
api_router.include_router(groups.router, prefix="/groups", tags=["Groups"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
