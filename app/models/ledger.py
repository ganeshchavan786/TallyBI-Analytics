"""
Ledger Pydantic Models
"""
from typing import Optional, List, Union
from pydantic import BaseModel, Field, field_validator


class LedgerBase(BaseModel):
    """Base ledger model with all 30 fields"""
    guid: str
    name: str
    parent: Optional[str] = None
    alias: Optional[str] = None
    description: Optional[str] = None
    notes: Optional[str] = None
    is_revenue: Optional[bool] = None
    is_deemedpositive: Optional[bool] = None
    opening_balance: Union[float, str] = Field(default=0)
    closing_balance: Union[float, str] = Field(default=0)
    mailing_name: Optional[str] = None
    mailing_address: Optional[str] = None
    mailing_state: Optional[str] = None
    mailing_country: Optional[str] = None
    mailing_pincode: Optional[str] = None
    email: Optional[str] = None
    mobile: Optional[str] = None
    it_pan: Optional[str] = None
    gstn: Optional[str] = None
    gst_registration_type: Optional[str] = None
    gst_supply_type: Optional[str] = None
    gst_duty_head: Optional[str] = None
    tax_rate: Union[float, str] = Field(default=0)
    bank_account_holder: Optional[str] = None
    bank_account_number: Optional[str] = None
    bank_ifsc: Optional[str] = None
    bank_swift: Optional[str] = None
    bank_name: Optional[str] = None
    bank_branch: Optional[str] = None
    bill_credit_period: Optional[str] = None
    
    @field_validator('opening_balance', 'closing_balance', 'tax_rate', mode='before')
    @classmethod
    def parse_decimal(cls, v):
        """Parse decimal values with commas"""
        if isinstance(v, str):
            # Remove commas and convert to float
            try:
                return float(v.replace(',', ''))
            except:
                return 0.0
        return v


class LedgerResponse(LedgerBase):
    """Response model for single ledger"""
    
    class Config:
        from_attributes = True


class LedgerListResponse(BaseModel):
    """Response model for ledger list"""
    ledgers: List[LedgerResponse]
    total: int
    skip: int
    limit: int


class LedgerBalanceResponse(BaseModel):
    """Response model for ledger balance"""
    guid: str
    name: str
    opening_balance: Union[float, str] = Field(default=0)
    debit: Union[float, str] = Field(default=0)
    credit: Union[float, str] = Field(default=0)
    closing_balance: Union[float, str] = Field(default=0)
    as_on_date: Optional[str] = None
    
    @field_validator('opening_balance', 'debit', 'credit', 'closing_balance', mode='before')
    @classmethod
    def parse_decimals(cls, v):
        """Parse decimal values with commas"""
        if isinstance(v, str):
            try:
                return float(v.replace(',', ''))
            except:
                return 0.0
        return v
