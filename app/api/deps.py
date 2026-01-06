"""
API Dependencies
Dependency injection for database sessions, services, and authentication
"""
from typing import Generator, Annotated
from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.services.tally_sync_service import TallySyncService
from app.services.ledger_service import LedgerService
from app.services.voucher_service import VoucherService
from app.services.report_service import ReportService
from app.repositories.ledger_repository import LedgerRepository
from app.repositories.voucher_repository import VoucherRepository
from app.repositories.group_repository import GroupRepository
from app.repositories.config_repository import ConfigRepository


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency
    Yields a database session and ensures it's closed after use
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Type alias for database dependency
DatabaseDep = Annotated[Session, Depends(get_db)]


# Repository dependencies
def get_ledger_repository(db: DatabaseDep) -> LedgerRepository:
    """Get ledger repository instance"""
    return LedgerRepository(db)


def get_voucher_repository(db: DatabaseDep) -> VoucherRepository:
    """Get voucher repository instance"""
    return VoucherRepository(db)


def get_group_repository(db: DatabaseDep) -> GroupRepository:
    """Get group repository instance"""
    return GroupRepository(db)


def get_config_repository(db: DatabaseDep) -> ConfigRepository:
    """Get config repository instance"""
    return ConfigRepository(db)


# Service dependencies
def get_tally_sync_service(
    db: DatabaseDep,
    config_repo: Annotated[ConfigRepository, Depends(get_config_repository)]
) -> TallySyncService:
    """Get Tally sync service instance"""
    return TallySyncService(db, config_repo)


def get_ledger_service(
    ledger_repo: Annotated[LedgerRepository, Depends(get_ledger_repository)]
) -> LedgerService:
    """Get ledger service instance"""
    return LedgerService(ledger_repo)


def get_voucher_service(
    voucher_repo: Annotated[VoucherRepository, Depends(get_voucher_repository)]
) -> VoucherService:
    """Get voucher service instance"""
    return VoucherService(voucher_repo)


def get_report_service(
    db: DatabaseDep,
    ledger_repo: Annotated[LedgerRepository, Depends(get_ledger_repository)],
    voucher_repo: Annotated[VoucherRepository, Depends(get_voucher_repository)]
) -> ReportService:
    """Get report service instance"""
    return ReportService(db, ledger_repo, voucher_repo)


# Type aliases for service dependencies
TallySyncServiceDep = Annotated[TallySyncService, Depends(get_tally_sync_service)]
LedgerServiceDep = Annotated[LedgerService, Depends(get_ledger_service)]
VoucherServiceDep = Annotated[VoucherService, Depends(get_voucher_service)]
ReportServiceDep = Annotated[ReportService, Depends(get_report_service)]
