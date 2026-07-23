from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Companies(BaseModel):
    company_name: str
    address: Optional[str]=None
    gstin: Optional[str]=None
    financial_year_start_dt: Any
    financial_year_end_dt: Any
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCompanies(BaseModel):
    company_name: str
    address: Optional[str]=None
    gstin: Optional[str]=None
    financial_year_start_dt: Any
    financial_year_end_dt: Any
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Items(BaseModel):
    company_id: int
    name: str
    hsn_code: Optional[str]=None
    unit: str
    gst_rate: Optional[float]=None
    opening_stock: Optional[float]=None
    current_stock: Optional[float]=None
    reorder_level: Optional[float]=None
    purchase_rate: Optional[float]=None
    sale_rate: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadItems(BaseModel):
    company_id: int
    name: str
    hsn_code: Optional[str]=None
    unit: str
    gst_rate: Optional[float]=None
    opening_stock: Optional[float]=None
    current_stock: Optional[float]=None
    reorder_level: Optional[float]=None
    purchase_rate: Optional[float]=None
    sale_rate: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Ledgers(BaseModel):
    company_id: int
    name: str
    group_name: str
    opening_balance: Optional[float]=None
    balance_type: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadLedgers(BaseModel):
    company_id: int
    name: str
    group_name: str
    opening_balance: Optional[float]=None
    balance_type: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    role: str
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: Optional[str]=None
    role: str
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class VoucherLines(BaseModel):
    voucher_id: int
    item_id: Optional[Union[int, float]]=None
    ledger_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    quantity: Optional[float]=None
    rate: Optional[float]=None
    amount: Optional[float]=None
    cgst_amount: Optional[float]=None
    sgst_amount: Optional[float]=None
    igst_amount: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadVoucherLines(BaseModel):
    voucher_id: int
    item_id: Optional[Union[int, float]]=None
    ledger_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    quantity: Optional[float]=None
    rate: Optional[float]=None
    amount: Optional[float]=None
    cgst_amount: Optional[float]=None
    sgst_amount: Optional[float]=None
    igst_amount: Optional[float]=None
    line_total: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Vouchers(BaseModel):
    company_id: int
    voucher_type: str
    voucher_number: str
    voucher_date_dt: Any
    party_ledger_id: Optional[Union[int, float]]=None
    total_amount: Optional[float]=None
    total_tax: Optional[float]=None
    net_amount: Optional[float]=None
    narration: Optional[str]=None
    is_posted: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVouchers(BaseModel):
    company_id: int
    voucher_type: str
    voucher_number: str
    voucher_date_dt: Any
    party_ledger_id: Optional[Union[int, float]]=None
    total_amount: Optional[float]=None
    total_tax: Optional[float]=None
    net_amount: Optional[float]=None
    narration: Optional[str]=None
    is_posted: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostLedgers(BaseModel):
    company_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    group_name: str = Field(..., max_length=100)
    opening_balance: Optional[Any]=None
    balance_type: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLedgersId(BaseModel):
    id: str = Field(..., max_length=100)
    company_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    group_name: str = Field(..., max_length=100)
    opening_balance: Optional[Any]=None
    balance_type: Optional[str]=None
    gstin: Optional[str]=None
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCompanies(BaseModel):
    company_name: str = Field(..., max_length=255)
    address: Optional[str]=None
    gstin: Optional[str]=None
    financial_year_start_dt: str = Field(..., max_length=100)
    financial_year_end_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCompaniesId(BaseModel):
    id: str = Field(..., max_length=100)
    company_name: str = Field(..., max_length=255)
    address: Optional[str]=None
    gstin: Optional[str]=None
    financial_year_start_dt: str = Field(..., max_length=100)
    financial_year_end_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    full_name: Optional[str]=None
    role: str = Field(..., max_length=50)
    phone: Optional[str]=None
    is_active: Optional[int]=None
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: Optional[str]=None
    role: str = Field(..., max_length=50)
    phone: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    last_login_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVoucherLines(BaseModel):
    voucher_id: Union[int, float] = Field(...)
    item_id: Optional[Union[int, float]]=None
    ledger_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    quantity: Optional[Any]=None
    rate: Optional[Any]=None
    amount: Optional[Any]=None
    cgst_amount: Optional[Any]=None
    sgst_amount: Optional[Any]=None
    igst_amount: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVoucherLinesId(BaseModel):
    id: str = Field(..., max_length=100)
    voucher_id: Union[int, float] = Field(...)
    item_id: Optional[Union[int, float]]=None
    ledger_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    quantity: Optional[Any]=None
    rate: Optional[Any]=None
    amount: Optional[Any]=None
    cgst_amount: Optional[Any]=None
    sgst_amount: Optional[Any]=None
    igst_amount: Optional[Any]=None
    line_total: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostItems(BaseModel):
    company_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    hsn_code: Optional[str]=None
    unit: str = Field(..., max_length=20)
    gst_rate: Optional[Any]=None
    opening_stock: Optional[Any]=None
    current_stock: Optional[Any]=None
    reorder_level: Optional[Any]=None
    purchase_rate: Optional[Any]=None
    sale_rate: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    company_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    hsn_code: Optional[str]=None
    unit: str = Field(..., max_length=20)
    gst_rate: Optional[Any]=None
    opening_stock: Optional[Any]=None
    current_stock: Optional[Any]=None
    reorder_level: Optional[Any]=None
    purchase_rate: Optional[Any]=None
    sale_rate: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostVouchers(BaseModel):
    company_id: Union[int, float] = Field(...)
    voucher_type: str = Field(..., max_length=50)
    voucher_number: str = Field(..., max_length=50)
    voucher_date_dt: str = Field(..., max_length=100)
    party_ledger_id: Optional[Union[int, float]]=None
    total_amount: Optional[Any]=None
    total_tax: Optional[Any]=None
    net_amount: Optional[Any]=None
    narration: Optional[str]=None
    is_posted: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVouchersId(BaseModel):
    id: str = Field(..., max_length=100)
    company_id: Union[int, float] = Field(...)
    voucher_type: str = Field(..., max_length=50)
    voucher_number: str = Field(..., max_length=50)
    voucher_date_dt: str = Field(..., max_length=100)
    party_ledger_id: Optional[Union[int, float]]=None
    total_amount: Optional[Any]=None
    total_tax: Optional[Any]=None
    net_amount: Optional[Any]=None
    narration: Optional[str]=None
    is_posted: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetLedgersIdQueryParams(BaseModel):
    """Query parameter validation for get_ledgers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLedgersIdQueryParams(BaseModel):
    """Query parameter validation for delete_ledgers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCompaniesIdQueryParams(BaseModel):
    """Query parameter validation for get_companies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCompaniesIdQueryParams(BaseModel):
    """Query parameter validation for delete_companies_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVouchersIdQueryParams(BaseModel):
    """Query parameter validation for get_vouchers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVoucherLinesIdQueryParams(BaseModel):
    """Query parameter validation for get_voucher_lines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVoucherLinesIdQueryParams(BaseModel):
    """Query parameter validation for delete_voucher_lines_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVouchersIdQueryParams(BaseModel):
    """Query parameter validation for delete_vouchers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
