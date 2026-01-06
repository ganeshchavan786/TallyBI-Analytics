"""
Voucher Pydantic Models
"""
from typing import Optional, List, Union
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, field_validator


class VoucherBase(BaseModel):
    """Base voucher model with all 13 fields"""
    guid: str
    date: Union[date, str]
    voucher_type: str
    voucher_number: str
    reference_number: Optional[str] = None
    reference_date: Optional[Union[date, str]] = None
    narration: Optional[str] = None
    party_name: Optional[str] = None
    place_of_supply: Optional[str] = None
    is_invoice: Optional[bool] = None
    is_accounting_voucher: Optional[bool] = None
    is_inventory_voucher: Optional[bool] = None
    is_order_voucher: Optional[bool] = None
    
    @field_validator('date', 'reference_date', mode='before')
    @classmethod
    def parse_date(cls, v):
        """Parse date values in various formats"""
        if v is None:
            return None
            
        # Handle integer format (e.g., 20250401)
        if isinstance(v, int):
            date_str = str(v)
            if len(date_str) == 8:
                from datetime import datetime
                try:
                    return datetime.strptime(date_str, '%Y%m%d').date()
                except:
                    return date_str
            return str(v)
        
        # Handle string format
        if isinstance(v, str):
            if not v or v.strip() == '':
                return None
            # Try YYYYMMDD format first
            if len(v) == 8 and v.isdigit():
                try:
                    from datetime import datetime
                    return datetime.strptime(v, '%Y%m%d').date()
                except:
                    pass
            # Handle Tally date format like '9-May-25'
            try:
                from datetime import datetime
                return datetime.strptime(v, '%d-%b-%y').date()
            except:
                return v  # Return as string if parsing fails
        
        return v


class VoucherResponse(VoucherBase):
    """Response model for single voucher"""
    
    class Config:
        from_attributes = True


class VoucherListResponse(BaseModel):
    """Response model for voucher list"""
    vouchers: List[VoucherResponse]
    total: int
    skip: int
    limit: int
