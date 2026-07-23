from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_ledgers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ledgers)
    query = query.filter(and_(models.Ledgers.id == id))

    ledgers_one = query.first()

    ledgers_one = (
        (
            ledgers_one.to_dict()
            if hasattr(ledgers_one, "to_dict")
            else vars(ledgers_one)
        )
        if ledgers_one
        else ledgers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ledgers_one": ledgers_one},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzZ2JvbGFuaXlhMDY1NEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI0NjVmZTc4M2RhNjQ0MjYzYjM5YTEwYjg2OTM5N2Y0YSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJzZ2JvbGFuaXlhIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg1NDM3Nzc5LCAiZXhwaXJ5X3RpbWUiOiAxNzg1NDM3Nzc5fUiLNW3bXz2oA-OleGD_6S6y2qK-LThSdyVcnh9gPpqvVYeF16dc9L3WWK6PmHQ-uDZqZY8LmKvCx1ILIXkWkwk",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_b43f30b2e9634b459c24044c9607efc5",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_ledgers(
    request: Request,
    db: Session,
):

    query = db.query(models.Ledgers)

    ledgers_all = query.all()
    ledgers_all = (
        [new_data.to_dict() for new_data in ledgers_all] if ledgers_all else ledgers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ledgers_all": ledgers_all},
    }
    return res


async def post_ledgers(
    request: Request,
    db: Session,
    raw_data: schemas.PostLedgers,
):
    company_id: Union[int, float] = raw_data.company_id
    name: str = raw_data.name
    group_name: str = raw_data.group_name
    opening_balance: float = raw_data.opening_balance
    balance_type: str = raw_data.balance_type
    gstin: str = raw_data.gstin
    phone: str = raw_data.phone
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "gstin": gstin,
        "phone": phone,
        "is_active": is_active,
        "company_id": company_id,
        "group_name": group_name,
        "balance_type": balance_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "opening_balance": opening_balance,
    }
    new_ledgers = models.Ledgers(**record_to_be_added)
    db.add(new_ledgers)
    db.commit()
    db.refresh(new_ledgers)
    ledgers_inserted_record = new_ledgers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ledgers_inserted_record": ledgers_inserted_record},
    }
    return res


async def put_ledgers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLedgersId,
):
    id: str = raw_data.id
    company_id: Union[int, float] = raw_data.company_id
    name: str = raw_data.name
    group_name: str = raw_data.group_name
    opening_balance: float = raw_data.opening_balance
    balance_type: str = raw_data.balance_type
    gstin: str = raw_data.gstin
    phone: str = raw_data.phone
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Ledgers)
    query = query.filter(and_(models.Ledgers.id == id))
    ledgers_edited_record = query.first()

    if ledgers_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "gstin": gstin,
            "phone": phone,
            "is_active": is_active,
            "company_id": company_id,
            "group_name": group_name,
            "balance_type": balance_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "opening_balance": opening_balance,
        }.items():
            setattr(ledgers_edited_record, key, value)

        db.commit()

        db.refresh(ledgers_edited_record)

        ledgers_edited_record = (
            ledgers_edited_record.to_dict()
            if hasattr(ledgers_edited_record, "to_dict")
            else vars(ledgers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ledgers_edited_record": ledgers_edited_record},
    }
    return res


async def delete_ledgers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ledgers)
    query = query.filter(and_(models.Ledgers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ledgers_deleted = record_to_delete.to_dict()
    else:
        ledgers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ledgers_deleted": ledgers_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """cRCwlf4luPonDghd618TryIP-3TDdyJTU1uZJjbYi0Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_companies(
    request: Request,
    db: Session,
):

    query = db.query(models.Companies)

    companies_all = query.all()
    companies_all = (
        [new_data.to_dict() for new_data in companies_all]
        if companies_all
        else companies_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_all": companies_all},
    }
    return res


async def get_companies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))

    companies_one = query.first()

    companies_one = (
        (
            companies_one.to_dict()
            if hasattr(companies_one, "to_dict")
            else vars(companies_one)
        )
        if companies_one
        else companies_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_one": companies_one},
    }
    return res


async def post_companies(
    request: Request,
    db: Session,
    raw_data: schemas.PostCompanies,
):
    company_name: str = raw_data.company_name
    address: str = raw_data.address
    gstin: str = raw_data.gstin
    financial_year_start_dt: str = convert_to_datetime(raw_data.financial_year_start_dt)
    financial_year_end_dt: str = convert_to_datetime(raw_data.financial_year_end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "gstin": gstin,
        "address": address,
        "company_name": company_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "financial_year_end_dt": financial_year_end_dt,
        "financial_year_start_dt": financial_year_start_dt,
    }
    new_companies = models.Companies(**record_to_be_added)
    db.add(new_companies)
    db.commit()
    db.refresh(new_companies)
    companies_inserted_record = new_companies.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_inserted_record": companies_inserted_record},
    }
    return res


async def put_companies_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCompaniesId,
):
    id: str = raw_data.id
    company_name: str = raw_data.company_name
    address: str = raw_data.address
    gstin: str = raw_data.gstin
    financial_year_start_dt: str = convert_to_datetime(raw_data.financial_year_start_dt)
    financial_year_end_dt: str = convert_to_datetime(raw_data.financial_year_end_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))
    companies_edited_record = query.first()

    if companies_edited_record:
        for key, value in {
            "id": id,
            "gstin": gstin,
            "address": address,
            "company_name": company_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "financial_year_end_dt": financial_year_end_dt,
            "financial_year_start_dt": financial_year_start_dt,
        }.items():
            setattr(companies_edited_record, key, value)

        db.commit()

        db.refresh(companies_edited_record)

        companies_edited_record = (
            companies_edited_record.to_dict()
            if hasattr(companies_edited_record, "to_dict")
            else vars(companies_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_edited_record": companies_edited_record},
    }
    return res


async def delete_companies_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Companies)
    query = query.filter(and_(models.Companies.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        companies_deleted = record_to_delete.to_dict()
    else:
        companies_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"companies_deleted": companies_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def get_vouchers(
    request: Request,
    db: Session,
):

    query = db.query(models.Vouchers)

    vouchers_all = query.all()
    vouchers_all = (
        [new_data.to_dict() for new_data in vouchers_all]
        if vouchers_all
        else vouchers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vouchers_all": vouchers_all},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    phone: str = raw_data.phone
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "last_login_dt": last_login_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    role: str = raw_data.role
    phone: str = raw_data.phone
    is_active: Union[int, float] = raw_data.is_active
    last_login_dt: str = convert_to_datetime(raw_data.last_login_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "last_login_dt": last_login_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def get_vouchers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vouchers)
    query = query.filter(and_(models.Vouchers.id == id))

    vouchers_one = query.first()

    vouchers_one = (
        (
            vouchers_one.to_dict()
            if hasattr(vouchers_one, "to_dict")
            else vars(vouchers_one)
        )
        if vouchers_one
        else vouchers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vouchers_one": vouchers_one},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_voucher_lines(
    request: Request,
    db: Session,
):

    query = db.query(models.VoucherLines)

    voucher_lines_all = query.all()
    voucher_lines_all = (
        [new_data.to_dict() for new_data in voucher_lines_all]
        if voucher_lines_all
        else voucher_lines_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voucher_lines_all": voucher_lines_all},
    }
    return res


async def get_items(
    request: Request,
    db: Session,
):

    query = db.query(models.Items)

    items_all = query.all()
    items_all = (
        [new_data.to_dict() for new_data in items_all] if items_all else items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_all": items_all},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Items)
    query = query.filter(and_(models.Items.id == id))

    items_one = query.first()

    items_one = (
        (items_one.to_dict() if hasattr(items_one, "to_dict") else vars(items_one))
        if items_one
        else items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_one": items_one},
    }
    return res


async def get_voucher_lines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoucherLines)
    query = query.filter(and_(models.VoucherLines.id == id))

    voucher_lines_one = query.first()

    voucher_lines_one = (
        (
            voucher_lines_one.to_dict()
            if hasattr(voucher_lines_one, "to_dict")
            else vars(voucher_lines_one)
        )
        if voucher_lines_one
        else voucher_lines_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voucher_lines_one": voucher_lines_one},
    }
    return res


async def post_voucher_lines(
    request: Request,
    db: Session,
    raw_data: schemas.PostVoucherLines,
):
    voucher_id: Union[int, float] = raw_data.voucher_id
    item_id: Union[int, float] = raw_data.item_id
    ledger_id: Union[int, float] = raw_data.ledger_id
    description: str = raw_data.description
    quantity: float = raw_data.quantity
    rate: float = raw_data.rate
    amount: float = raw_data.amount
    cgst_amount: float = raw_data.cgst_amount
    sgst_amount: float = raw_data.sgst_amount
    igst_amount: float = raw_data.igst_amount
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rate": rate,
        "amount": amount,
        "item_id": item_id,
        "quantity": quantity,
        "ledger_id": ledger_id,
        "line_total": line_total,
        "voucher_id": voucher_id,
        "cgst_amount": cgst_amount,
        "description": description,
        "igst_amount": igst_amount,
        "sgst_amount": sgst_amount,
        "created_at_dt": created_at_dt,
    }
    new_voucher_lines = models.VoucherLines(**record_to_be_added)
    db.add(new_voucher_lines)
    db.commit()
    db.refresh(new_voucher_lines)
    voucher_lines_inserted_record = new_voucher_lines.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voucher_lines_inserted_record": voucher_lines_inserted_record},
    }
    return res


async def put_voucher_lines_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVoucherLinesId,
):
    id: str = raw_data.id
    voucher_id: Union[int, float] = raw_data.voucher_id
    item_id: Union[int, float] = raw_data.item_id
    ledger_id: Union[int, float] = raw_data.ledger_id
    description: str = raw_data.description
    quantity: float = raw_data.quantity
    rate: float = raw_data.rate
    amount: float = raw_data.amount
    cgst_amount: float = raw_data.cgst_amount
    sgst_amount: float = raw_data.sgst_amount
    igst_amount: float = raw_data.igst_amount
    line_total: float = raw_data.line_total
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.VoucherLines)
    query = query.filter(and_(models.VoucherLines.id == id))
    voucher_lines_edited_record = query.first()

    if voucher_lines_edited_record:
        for key, value in {
            "id": id,
            "rate": rate,
            "amount": amount,
            "item_id": item_id,
            "quantity": quantity,
            "ledger_id": ledger_id,
            "line_total": line_total,
            "voucher_id": voucher_id,
            "cgst_amount": cgst_amount,
            "description": description,
            "igst_amount": igst_amount,
            "sgst_amount": sgst_amount,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(voucher_lines_edited_record, key, value)

        db.commit()

        db.refresh(voucher_lines_edited_record)

        voucher_lines_edited_record = (
            voucher_lines_edited_record.to_dict()
            if hasattr(voucher_lines_edited_record, "to_dict")
            else vars(voucher_lines_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voucher_lines_edited_record": voucher_lines_edited_record},
    }
    return res


async def delete_voucher_lines_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VoucherLines)
    query = query.filter(and_(models.VoucherLines.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        voucher_lines_deleted = record_to_delete.to_dict()
    else:
        voucher_lines_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"voucher_lines_deleted": voucher_lines_deleted},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def post_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostItems,
):
    company_id: Union[int, float] = raw_data.company_id
    name: str = raw_data.name
    hsn_code: str = raw_data.hsn_code
    unit: str = raw_data.unit
    gst_rate: float = raw_data.gst_rate
    opening_stock: float = raw_data.opening_stock
    current_stock: float = raw_data.current_stock
    reorder_level: float = raw_data.reorder_level
    purchase_rate: float = raw_data.purchase_rate
    sale_rate: float = raw_data.sale_rate
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "unit": unit,
        "gst_rate": gst_rate,
        "hsn_code": hsn_code,
        "is_active": is_active,
        "sale_rate": sale_rate,
        "company_id": company_id,
        "created_at_dt": created_at_dt,
        "current_stock": current_stock,
        "opening_stock": opening_stock,
        "purchase_rate": purchase_rate,
        "reorder_level": reorder_level,
        "updated_at_dt": updated_at_dt,
    }
    new_items = models.Items(**record_to_be_added)
    db.add(new_items)
    db.commit()
    db.refresh(new_items)
    items_inserted_record = new_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_inserted_record": items_inserted_record},
    }
    return res


async def put_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutItemsId,
):
    id: str = raw_data.id
    company_id: Union[int, float] = raw_data.company_id
    name: str = raw_data.name
    hsn_code: str = raw_data.hsn_code
    unit: str = raw_data.unit
    gst_rate: float = raw_data.gst_rate
    opening_stock: float = raw_data.opening_stock
    current_stock: float = raw_data.current_stock
    reorder_level: float = raw_data.reorder_level
    purchase_rate: float = raw_data.purchase_rate
    sale_rate: float = raw_data.sale_rate
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Items)
    query = query.filter(and_(models.Items.id == id))
    items_edited_record = query.first()

    if items_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "unit": unit,
            "gst_rate": gst_rate,
            "hsn_code": hsn_code,
            "is_active": is_active,
            "sale_rate": sale_rate,
            "company_id": company_id,
            "created_at_dt": created_at_dt,
            "current_stock": current_stock,
            "opening_stock": opening_stock,
            "purchase_rate": purchase_rate,
            "reorder_level": reorder_level,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(items_edited_record, key, value)

        db.commit()

        db.refresh(items_edited_record)

        items_edited_record = (
            items_edited_record.to_dict()
            if hasattr(items_edited_record, "to_dict")
            else vars(items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_edited_record": items_edited_record},
    }
    return res


async def delete_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Items)
    query = query.filter(and_(models.Items.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        items_deleted = record_to_delete.to_dict()
    else:
        items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"items_deleted": items_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """cRCwlf4luPonDghd618TryIP-3TDdyJTU1uZJjbYi0Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def post_vouchers(
    request: Request,
    db: Session,
    raw_data: schemas.PostVouchers,
):
    company_id: Union[int, float] = raw_data.company_id
    voucher_type: str = raw_data.voucher_type
    voucher_number: str = raw_data.voucher_number
    voucher_date_dt: str = convert_to_datetime(raw_data.voucher_date_dt)
    party_ledger_id: Union[int, float] = raw_data.party_ledger_id
    total_amount: float = raw_data.total_amount
    total_tax: float = raw_data.total_tax
    net_amount: float = raw_data.net_amount
    narration: str = raw_data.narration
    is_posted: Union[int, float] = raw_data.is_posted
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_posted": is_posted,
        "narration": narration,
        "total_tax": total_tax,
        "company_id": company_id,
        "net_amount": net_amount,
        "total_amount": total_amount,
        "voucher_type": voucher_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "voucher_number": voucher_number,
        "party_ledger_id": party_ledger_id,
        "voucher_date_dt": voucher_date_dt,
        "created_by_user_id": created_by_user_id,
    }
    new_vouchers = models.Vouchers(**record_to_be_added)
    db.add(new_vouchers)
    db.commit()
    db.refresh(new_vouchers)
    vouchers_inserted_record = new_vouchers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vouchers_inserted_record": vouchers_inserted_record},
    }
    return res


async def put_vouchers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVouchersId,
):
    id: str = raw_data.id
    company_id: Union[int, float] = raw_data.company_id
    voucher_type: str = raw_data.voucher_type
    voucher_number: str = raw_data.voucher_number
    voucher_date_dt: str = convert_to_datetime(raw_data.voucher_date_dt)
    party_ledger_id: Union[int, float] = raw_data.party_ledger_id
    total_amount: float = raw_data.total_amount
    total_tax: float = raw_data.total_tax
    net_amount: float = raw_data.net_amount
    narration: str = raw_data.narration
    is_posted: Union[int, float] = raw_data.is_posted
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Vouchers)
    query = query.filter(and_(models.Vouchers.id == id))
    vouchers_edited_record = query.first()

    if vouchers_edited_record:
        for key, value in {
            "id": id,
            "is_posted": is_posted,
            "narration": narration,
            "total_tax": total_tax,
            "company_id": company_id,
            "net_amount": net_amount,
            "total_amount": total_amount,
            "voucher_type": voucher_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "voucher_number": voucher_number,
            "party_ledger_id": party_ledger_id,
            "voucher_date_dt": voucher_date_dt,
            "created_by_user_id": created_by_user_id,
        }.items():
            setattr(vouchers_edited_record, key, value)

        db.commit()

        db.refresh(vouchers_edited_record)

        vouchers_edited_record = (
            vouchers_edited_record.to_dict()
            if hasattr(vouchers_edited_record, "to_dict")
            else vars(vouchers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vouchers_edited_record": vouchers_edited_record},
    }
    return res


async def delete_vouchers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Vouchers)
    query = query.filter(and_(models.Vouchers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vouchers_deleted = record_to_delete.to_dict()
    else:
        vouchers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vouchers_deleted": vouchers_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """cRCwlf4luPonDghd618TryIP-3TDdyJTU1uZJjbYi0Y=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
