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


async def get_wallet_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.WalletTransactions)

    wallet_transactions_all = query.all()
    wallet_transactions_all = (
        [new_data.to_dict() for new_data in wallet_transactions_all]
        if wallet_transactions_all
        else wallet_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_transactions_all": wallet_transactions_all},
    }
    return res


async def get_rides(
    request: Request,
    db: Session,
):

    query = db.query(models.Rides)

    rides_all = query.all()
    rides_all = (
        [new_data.to_dict() for new_data in rides_all] if rides_all else rides_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_all": rides_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_saved_addresses(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedAddresses)

    saved_addresses_all = query.all()
    saved_addresses_all = (
        [new_data.to_dict() for new_data in saved_addresses_all]
        if saved_addresses_all
        else saved_addresses_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_all": saved_addresses_all},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzdWxla2hhcmFqa2Fwb29yQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjYyZmU2MTM4ZGQ4MDQ4YTNhYTBmZGNlYWE2ZjlhYWJmIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIkdzbVJ1c3NpYSIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MDY2MTY5MSwgImV4cGlyeV90aW1lIjogMTc4MDY2MTY5MX3cbKqgFV3HKMpJ45aPlvpuSioXXBUj9eibuKFJ8avQ78-qUkBzrvSCNyth5YG78dPYajRPYoUzBhs1wPs6LgUI",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_2f89fd4329b14426b69e7ba9a0f8eca7",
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

    secret_key = """1F6SIJCz3xXLjWcB879M6nmqUJii6naJhQGDB71PtQY="""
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

    secret_key = """1F6SIJCz3xXLjWcB879M6nmqUJii6naJhQGDB71PtQY="""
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


async def get_drivers(
    request: Request,
    db: Session,
):

    query = db.query(models.Drivers)

    drivers_all = query.all()
    drivers_all = (
        [new_data.to_dict() for new_data in drivers_all] if drivers_all else drivers_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_all": drivers_all},
    }
    return res


async def get_referrals(
    request: Request,
    db: Session,
):

    query = db.query(models.Referrals)

    referrals_all = query.all()
    referrals_all = (
        [new_data.to_dict() for new_data in referrals_all]
        if referrals_all
        else referrals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_all": referrals_all},
    }
    return res


async def get_driver_earnings(
    request: Request,
    db: Session,
):

    query = db.query(models.DriverEarnings)

    driver_earnings_all = query.all()
    driver_earnings_all = (
        [new_data.to_dict() for new_data in driver_earnings_all]
        if driver_earnings_all
        else driver_earnings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_all": driver_earnings_all},
    }
    return res


async def get_promo_redemptions(
    request: Request,
    db: Session,
):

    query = db.query(models.PromoRedemptions)

    promo_redemptions_all = query.all()
    promo_redemptions_all = (
        [new_data.to_dict() for new_data in promo_redemptions_all]
        if promo_redemptions_all
        else promo_redemptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_redemptions_all": promo_redemptions_all},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_fare_configs(
    request: Request,
    db: Session,
):

    query = db.query(models.FareConfigs)

    fare_configs_all = query.all()
    fare_configs_all = (
        [new_data.to_dict() for new_data in fare_configs_all]
        if fare_configs_all
        else fare_configs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_configs_all": fare_configs_all},
    }
    return res


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_emergency_contacts(
    request: Request,
    db: Session,
):

    query = db.query(models.EmergencyContacts)

    emergency_contacts_all = query.all()
    emergency_contacts_all = (
        [new_data.to_dict() for new_data in emergency_contacts_all]
        if emergency_contacts_all
        else emergency_contacts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_all": emergency_contacts_all},
    }
    return res


async def get_ride_ratings(
    request: Request,
    db: Session,
):

    query = db.query(models.RideRatings)

    ride_ratings_all = query.all()
    ride_ratings_all = (
        [new_data.to_dict() for new_data in ride_ratings_all]
        if ride_ratings_all
        else ride_ratings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_all": ride_ratings_all},
    }
    return res


async def get_driver_incentives(
    request: Request,
    db: Session,
):

    query = db.query(models.DriverIncentives)

    driver_incentives_all = query.all()
    driver_incentives_all = (
        [new_data.to_dict() for new_data in driver_incentives_all]
        if driver_incentives_all
        else driver_incentives_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_incentives_all": driver_incentives_all},
    }
    return res


async def get_driver_incentives_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverIncentives)
    query = query.filter(and_(models.DriverIncentives.id == id))

    driver_incentives_one = query.first()

    driver_incentives_one = (
        (
            driver_incentives_one.to_dict()
            if hasattr(driver_incentives_one, "to_dict")
            else vars(driver_incentives_one)
        )
        if driver_incentives_one
        else driver_incentives_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_incentives_one": driver_incentives_one},
    }
    return res


async def post_driver_incentives(
    request: Request,
    db: Session,
    raw_data: schemas.PostDriverIncentives,
):
    driver_id: Union[int, float] = raw_data.driver_id
    incentive_type: str = raw_data.incentive_type
    target_rides: Union[int, float] = raw_data.target_rides
    bonus_amount: float = raw_data.bonus_amount
    is_achieved: Union[int, float] = raw_data.is_achieved
    achieved_at_dt: str = convert_to_datetime(raw_data.achieved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "driver_id": driver_id,
        "is_achieved": is_achieved,
        "bonus_amount": bonus_amount,
        "target_rides": target_rides,
        "created_at_dt": created_at_dt,
        "achieved_at_dt": achieved_at_dt,
        "incentive_type": incentive_type,
    }
    new_driver_incentives = models.DriverIncentives(**record_to_be_added)
    db.add(new_driver_incentives)
    db.commit()
    db.refresh(new_driver_incentives)
    driver_incentives_inserted_record = new_driver_incentives.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "driver_incentives_inserted_record": driver_incentives_inserted_record
        },
    }
    return res


async def put_driver_incentives_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriverIncentivesId,
):
    id: str = raw_data.id
    driver_id: Union[int, float] = raw_data.driver_id
    incentive_type: str = raw_data.incentive_type
    target_rides: Union[int, float] = raw_data.target_rides
    bonus_amount: float = raw_data.bonus_amount
    is_achieved: Union[int, float] = raw_data.is_achieved
    achieved_at_dt: str = convert_to_datetime(raw_data.achieved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DriverIncentives)
    query = query.filter(and_(models.DriverIncentives.id == id))
    driver_incentives_edited_record = query.first()

    if driver_incentives_edited_record:
        for key, value in {
            "id": id,
            "driver_id": driver_id,
            "is_achieved": is_achieved,
            "bonus_amount": bonus_amount,
            "target_rides": target_rides,
            "created_at_dt": created_at_dt,
            "achieved_at_dt": achieved_at_dt,
            "incentive_type": incentive_type,
        }.items():
            setattr(driver_incentives_edited_record, key, value)

        db.commit()

        db.refresh(driver_incentives_edited_record)

        driver_incentives_edited_record = (
            driver_incentives_edited_record.to_dict()
            if hasattr(driver_incentives_edited_record, "to_dict")
            else vars(driver_incentives_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_incentives_edited_record": driver_incentives_edited_record},
    }
    return res


async def get_driver_earnings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverEarnings)
    query = query.filter(and_(models.DriverEarnings.id == id))

    driver_earnings_one = query.first()

    driver_earnings_one = (
        (
            driver_earnings_one.to_dict()
            if hasattr(driver_earnings_one, "to_dict")
            else vars(driver_earnings_one)
        )
        if driver_earnings_one
        else driver_earnings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_one": driver_earnings_one},
    }
    return res


async def post_driver_earnings(
    request: Request,
    db: Session,
    raw_data: schemas.PostDriverEarnings,
):
    driver_id: Union[int, float] = raw_data.driver_id
    ride_id: Union[int, float] = raw_data.ride_id
    gross_fare: float = raw_data.gross_fare
    platform_commission: float = raw_data.platform_commission
    net_earning: float = raw_data.net_earning
    payout_status: str = raw_data.payout_status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "driver_id": driver_id,
        "gross_fare": gross_fare,
        "paid_at_dt": paid_at_dt,
        "net_earning": net_earning,
        "created_at_dt": created_at_dt,
        "payout_status": payout_status,
        "platform_commission": platform_commission,
    }
    new_driver_earnings = models.DriverEarnings(**record_to_be_added)
    db.add(new_driver_earnings)
    db.commit()
    db.refresh(new_driver_earnings)
    driver_earnings_inserted_record = new_driver_earnings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_inserted_record": driver_earnings_inserted_record},
    }
    return res


async def put_driver_earnings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriverEarningsId,
):
    id: str = raw_data.id
    driver_id: Union[int, float] = raw_data.driver_id
    ride_id: Union[int, float] = raw_data.ride_id
    gross_fare: float = raw_data.gross_fare
    platform_commission: float = raw_data.platform_commission
    net_earning: float = raw_data.net_earning
    payout_status: str = raw_data.payout_status
    paid_at_dt: str = convert_to_datetime(raw_data.paid_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DriverEarnings)
    query = query.filter(and_(models.DriverEarnings.id == id))
    driver_earnings_edited_record = query.first()

    if driver_earnings_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "driver_id": driver_id,
            "gross_fare": gross_fare,
            "paid_at_dt": paid_at_dt,
            "net_earning": net_earning,
            "created_at_dt": created_at_dt,
            "payout_status": payout_status,
            "platform_commission": platform_commission,
        }.items():
            setattr(driver_earnings_edited_record, key, value)

        db.commit()

        db.refresh(driver_earnings_edited_record)

        driver_earnings_edited_record = (
            driver_earnings_edited_record.to_dict()
            if hasattr(driver_earnings_edited_record, "to_dict")
            else vars(driver_earnings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_edited_record": driver_earnings_edited_record},
    }
    return res


async def delete_driver_earnings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverEarnings)
    query = query.filter(and_(models.DriverEarnings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        driver_earnings_deleted = record_to_delete.to_dict()
    else:
        driver_earnings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_earnings_deleted": driver_earnings_deleted},
    }
    return res


async def get_sos_events(
    request: Request,
    db: Session,
):

    query = db.query(models.SosEvents)

    sos_events_all = query.all()
    sos_events_all = (
        [new_data.to_dict() for new_data in sos_events_all]
        if sos_events_all
        else sos_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_all": sos_events_all},
    }
    return res


async def get_promo_redemptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoRedemptions)
    query = query.filter(and_(models.PromoRedemptions.id == id))

    promo_redemptions_one = query.first()

    promo_redemptions_one = (
        (
            promo_redemptions_one.to_dict()
            if hasattr(promo_redemptions_one, "to_dict")
            else vars(promo_redemptions_one)
        )
        if promo_redemptions_one
        else promo_redemptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_redemptions_one": promo_redemptions_one},
    }
    return res


async def post_promo_redemptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromoRedemptions,
):
    promo_code_id: Union[int, float] = raw_data.promo_code_id
    user_id: Union[int, float] = raw_data.user_id
    ride_id: Union[int, float] = raw_data.ride_id
    discount_applied: float = raw_data.discount_applied
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "promo_code_id": promo_code_id,
        "discount_applied": discount_applied,
    }
    new_promo_redemptions = models.PromoRedemptions(**record_to_be_added)
    db.add(new_promo_redemptions)
    db.commit()
    db.refresh(new_promo_redemptions)
    promo_redemptions_inserted_record = new_promo_redemptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "promo_redemptions_inserted_record": promo_redemptions_inserted_record
        },
    }
    return res


async def put_promo_redemptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromoRedemptionsId,
):
    id: str = raw_data.id
    promo_code_id: Union[int, float] = raw_data.promo_code_id
    user_id: Union[int, float] = raw_data.user_id
    ride_id: Union[int, float] = raw_data.ride_id
    discount_applied: float = raw_data.discount_applied
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PromoRedemptions)
    query = query.filter(and_(models.PromoRedemptions.id == id))
    promo_redemptions_edited_record = query.first()

    if promo_redemptions_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "promo_code_id": promo_code_id,
            "discount_applied": discount_applied,
        }.items():
            setattr(promo_redemptions_edited_record, key, value)

        db.commit()

        db.refresh(promo_redemptions_edited_record)

        promo_redemptions_edited_record = (
            promo_redemptions_edited_record.to_dict()
            if hasattr(promo_redemptions_edited_record, "to_dict")
            else vars(promo_redemptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_redemptions_edited_record": promo_redemptions_edited_record},
    }
    return res


async def delete_promo_redemptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoRedemptions)
    query = query.filter(and_(models.PromoRedemptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promo_redemptions_deleted = record_to_delete.to_dict()
    else:
        promo_redemptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_redemptions_deleted": promo_redemptions_deleted},
    }
    return res


async def get_referrals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))

    referrals_one = query.first()

    referrals_one = (
        (
            referrals_one.to_dict()
            if hasattr(referrals_one, "to_dict")
            else vars(referrals_one)
        )
        if referrals_one
        else referrals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_one": referrals_one},
    }
    return res


async def post_referrals(
    request: Request,
    db: Session,
    raw_data: schemas.PostReferrals,
):
    referrer_user_id: Union[int, float] = raw_data.referrer_user_id
    referred_user_id: Union[int, float] = raw_data.referred_user_id
    wallet_credit_amount: float = raw_data.wallet_credit_amount
    is_credited: Union[int, float] = raw_data.is_credited
    credited_at_dt: str = convert_to_datetime(raw_data.credited_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_credited": is_credited,
        "created_at_dt": created_at_dt,
        "credited_at_dt": credited_at_dt,
        "referred_user_id": referred_user_id,
        "referrer_user_id": referrer_user_id,
        "wallet_credit_amount": wallet_credit_amount,
    }
    new_referrals = models.Referrals(**record_to_be_added)
    db.add(new_referrals)
    db.commit()
    db.refresh(new_referrals)
    referrals_inserted_record = new_referrals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_inserted_record": referrals_inserted_record},
    }
    return res


async def put_referrals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReferralsId,
):
    id: str = raw_data.id
    referrer_user_id: Union[int, float] = raw_data.referrer_user_id
    referred_user_id: Union[int, float] = raw_data.referred_user_id
    wallet_credit_amount: float = raw_data.wallet_credit_amount
    is_credited: Union[int, float] = raw_data.is_credited
    credited_at_dt: str = convert_to_datetime(raw_data.credited_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))
    referrals_edited_record = query.first()

    if referrals_edited_record:
        for key, value in {
            "id": id,
            "is_credited": is_credited,
            "created_at_dt": created_at_dt,
            "credited_at_dt": credited_at_dt,
            "referred_user_id": referred_user_id,
            "referrer_user_id": referrer_user_id,
            "wallet_credit_amount": wallet_credit_amount,
        }.items():
            setattr(referrals_edited_record, key, value)

        db.commit()

        db.refresh(referrals_edited_record)

        referrals_edited_record = (
            referrals_edited_record.to_dict()
            if hasattr(referrals_edited_record, "to_dict")
            else vars(referrals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_edited_record": referrals_edited_record},
    }
    return res


async def delete_referrals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Referrals)
    query = query.filter(and_(models.Referrals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        referrals_deleted = record_to_delete.to_dict()
    else:
        referrals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"referrals_deleted": referrals_deleted},
    }
    return res


async def get_driver_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.DriverDocuments)

    driver_documents_all = query.all()
    driver_documents_all = (
        [new_data.to_dict() for new_data in driver_documents_all]
        if driver_documents_all
        else driver_documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_all": driver_documents_all},
    }
    return res


async def get_wallet_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalletTransactions)
    query = query.filter(and_(models.WalletTransactions.id == id))

    wallet_transactions_one = query.first()

    wallet_transactions_one = (
        (
            wallet_transactions_one.to_dict()
            if hasattr(wallet_transactions_one, "to_dict")
            else vars(wallet_transactions_one)
        )
        if wallet_transactions_one
        else wallet_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_transactions_one": wallet_transactions_one},
    }
    return res


async def post_wallet_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostWalletTransactions,
):
    user_id: Union[int, float] = raw_data.user_id
    transaction_type: str = raw_data.transaction_type
    amount: float = raw_data.amount
    balance_after: float = raw_data.balance_after
    reference_id: Union[int, float] = raw_data.reference_id
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "user_id": user_id,
        "description": description,
        "reference_id": reference_id,
        "balance_after": balance_after,
        "created_at_dt": created_at_dt,
        "transaction_type": transaction_type,
    }
    new_wallet_transactions = models.WalletTransactions(**record_to_be_added)
    db.add(new_wallet_transactions)
    db.commit()
    db.refresh(new_wallet_transactions)
    wallet_transactions_inserted_record = new_wallet_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wallet_transactions_inserted_record": wallet_transactions_inserted_record
        },
    }
    return res


async def put_wallet_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWalletTransactionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    transaction_type: str = raw_data.transaction_type
    amount: float = raw_data.amount
    balance_after: float = raw_data.balance_after
    reference_id: Union[int, float] = raw_data.reference_id
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WalletTransactions)
    query = query.filter(and_(models.WalletTransactions.id == id))
    wallet_transactions_edited_record = query.first()

    if wallet_transactions_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "user_id": user_id,
            "description": description,
            "reference_id": reference_id,
            "balance_after": balance_after,
            "created_at_dt": created_at_dt,
            "transaction_type": transaction_type,
        }.items():
            setattr(wallet_transactions_edited_record, key, value)

        db.commit()

        db.refresh(wallet_transactions_edited_record)

        wallet_transactions_edited_record = (
            wallet_transactions_edited_record.to_dict()
            if hasattr(wallet_transactions_edited_record, "to_dict")
            else vars(wallet_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "wallet_transactions_edited_record": wallet_transactions_edited_record
        },
    }
    return res


async def delete_wallet_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WalletTransactions)
    query = query.filter(and_(models.WalletTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        wallet_transactions_deleted = record_to_delete.to_dict()
    else:
        wallet_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"wallet_transactions_deleted": wallet_transactions_deleted},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    ride_id: Union[int, float] = raw_data.ride_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "ride_id": ride_id,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notification_type: str = raw_data.notification_type
    title: str = raw_data.title
    body: str = raw_data.body
    is_read: Union[int, float] = raw_data.is_read
    ride_id: Union[int, float] = raw_data.ride_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "ride_id": ride_id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_promo_codes(
    request: Request,
    db: Session,
):

    query = db.query(models.PromoCodes)

    promo_codes_all = query.all()
    promo_codes_all = (
        [new_data.to_dict() for new_data in promo_codes_all]
        if promo_codes_all
        else promo_codes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_all": promo_codes_all},
    }
    return res


async def get_fare_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FareConfigs)
    query = query.filter(and_(models.FareConfigs.id == id))

    fare_configs_one = query.first()

    fare_configs_one = (
        (
            fare_configs_one.to_dict()
            if hasattr(fare_configs_one, "to_dict")
            else vars(fare_configs_one)
        )
        if fare_configs_one
        else fare_configs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_configs_one": fare_configs_one},
    }
    return res


async def post_fare_configs(
    request: Request,
    db: Session,
    raw_data: schemas.PostFareConfigs,
):
    ride_category: str = raw_data.ride_category
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    per_min_rate: float = raw_data.per_min_rate
    surge_cap_multiplier: float = raw_data.surge_cap_multiplier
    is_active: Union[int, float] = raw_data.is_active
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "base_fare": base_fare,
        "is_active": is_active,
        "per_km_rate": per_km_rate,
        "per_min_rate": per_min_rate,
        "created_at_dt": created_at_dt,
        "ride_category": ride_category,
        "updated_at_dt": updated_at_dt,
        "surge_cap_multiplier": surge_cap_multiplier,
    }
    new_fare_configs = models.FareConfigs(**record_to_be_added)
    db.add(new_fare_configs)
    db.commit()
    db.refresh(new_fare_configs)
    fare_configs_inserted_record = new_fare_configs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_configs_inserted_record": fare_configs_inserted_record},
    }
    return res


async def put_fare_configs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFareConfigsId,
):
    id: str = raw_data.id
    ride_category: str = raw_data.ride_category
    base_fare: float = raw_data.base_fare
    per_km_rate: float = raw_data.per_km_rate
    per_min_rate: float = raw_data.per_min_rate
    surge_cap_multiplier: float = raw_data.surge_cap_multiplier
    is_active: Union[int, float] = raw_data.is_active
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FareConfigs)
    query = query.filter(and_(models.FareConfigs.id == id))
    fare_configs_edited_record = query.first()

    if fare_configs_edited_record:
        for key, value in {
            "id": id,
            "base_fare": base_fare,
            "is_active": is_active,
            "per_km_rate": per_km_rate,
            "per_min_rate": per_min_rate,
            "created_at_dt": created_at_dt,
            "ride_category": ride_category,
            "updated_at_dt": updated_at_dt,
            "surge_cap_multiplier": surge_cap_multiplier,
        }.items():
            setattr(fare_configs_edited_record, key, value)

        db.commit()

        db.refresh(fare_configs_edited_record)

        fare_configs_edited_record = (
            fare_configs_edited_record.to_dict()
            if hasattr(fare_configs_edited_record, "to_dict")
            else vars(fare_configs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_configs_edited_record": fare_configs_edited_record},
    }
    return res


async def delete_fare_configs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FareConfigs)
    query = query.filter(and_(models.FareConfigs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        fare_configs_deleted = record_to_delete.to_dict()
    else:
        fare_configs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"fare_configs_deleted": fare_configs_deleted},
    }
    return res


async def get_support_tickets(
    request: Request,
    db: Session,
):

    query = db.query(models.SupportTickets)

    support_tickets_all = query.all()
    support_tickets_all = (
        [new_data.to_dict() for new_data in support_tickets_all]
        if support_tickets_all
        else support_tickets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_all": support_tickets_all},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    ride_id: Union[int, float] = raw_data.ride_id
    amount: float = raw_data.amount
    method: str = raw_data.method
    status: str = raw_data.status
    transaction_ref: str = raw_data.transaction_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "amount": amount,
        "method": method,
        "status": status,
        "ride_id": ride_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "transaction_ref": transaction_ref,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    amount: float = raw_data.amount
    method: str = raw_data.method
    status: str = raw_data.status
    transaction_ref: str = raw_data.transaction_ref
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "method": method,
            "status": status,
            "ride_id": ride_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "transaction_ref": transaction_ref,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
    }
    return res


async def get_ride_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideRatings)
    query = query.filter(and_(models.RideRatings.id == id))

    ride_ratings_one = query.first()

    ride_ratings_one = (
        (
            ride_ratings_one.to_dict()
            if hasattr(ride_ratings_one, "to_dict")
            else vars(ride_ratings_one)
        )
        if ride_ratings_one
        else ride_ratings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_one": ride_ratings_one},
    }
    return res


async def post_ride_ratings(
    request: Request,
    db: Session,
    raw_data: schemas.PostRideRatings,
):
    ride_id: Union[int, float] = raw_data.ride_id
    rider_id: Union[int, float] = raw_data.rider_id
    driver_id: Union[int, float] = raw_data.driver_id
    rider_to_driver_score: Union[int, float] = raw_data.rider_to_driver_score
    driver_to_rider_score: Union[int, float] = raw_data.driver_to_rider_score
    rider_comment: str = raw_data.rider_comment
    driver_comment: str = raw_data.driver_comment
    is_flagged: Union[int, float] = raw_data.is_flagged
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "rider_id": rider_id,
        "driver_id": driver_id,
        "is_flagged": is_flagged,
        "created_at_dt": created_at_dt,
        "rider_comment": rider_comment,
        "driver_comment": driver_comment,
        "driver_to_rider_score": driver_to_rider_score,
        "rider_to_driver_score": rider_to_driver_score,
    }
    new_ride_ratings = models.RideRatings(**record_to_be_added)
    db.add(new_ride_ratings)
    db.commit()
    db.refresh(new_ride_ratings)
    ride_ratings_inserted_record = new_ride_ratings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_inserted_record": ride_ratings_inserted_record},
    }
    return res


async def put_ride_ratings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRideRatingsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    rider_id: Union[int, float] = raw_data.rider_id
    driver_id: Union[int, float] = raw_data.driver_id
    rider_to_driver_score: Union[int, float] = raw_data.rider_to_driver_score
    driver_to_rider_score: Union[int, float] = raw_data.driver_to_rider_score
    rider_comment: str = raw_data.rider_comment
    driver_comment: str = raw_data.driver_comment
    is_flagged: Union[int, float] = raw_data.is_flagged
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RideRatings)
    query = query.filter(and_(models.RideRatings.id == id))
    ride_ratings_edited_record = query.first()

    if ride_ratings_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "rider_id": rider_id,
            "driver_id": driver_id,
            "is_flagged": is_flagged,
            "created_at_dt": created_at_dt,
            "rider_comment": rider_comment,
            "driver_comment": driver_comment,
            "driver_to_rider_score": driver_to_rider_score,
            "rider_to_driver_score": rider_to_driver_score,
        }.items():
            setattr(ride_ratings_edited_record, key, value)

        db.commit()

        db.refresh(ride_ratings_edited_record)

        ride_ratings_edited_record = (
            ride_ratings_edited_record.to_dict()
            if hasattr(ride_ratings_edited_record, "to_dict")
            else vars(ride_ratings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_edited_record": ride_ratings_edited_record},
    }
    return res


async def delete_ride_ratings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RideRatings)
    query = query.filter(and_(models.RideRatings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ride_ratings_deleted = record_to_delete.to_dict()
    else:
        ride_ratings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ride_ratings_deleted": ride_ratings_deleted},
    }
    return res


async def get_rides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))

    rides_one = query.first()

    rides_one = (
        (rides_one.to_dict() if hasattr(rides_one, "to_dict") else vars(rides_one))
        if rides_one
        else rides_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_one": rides_one},
    }
    return res


async def post_rides(
    request: Request,
    db: Session,
    raw_data: schemas.PostRides,
):
    rider_id: Union[int, float] = raw_data.rider_id
    driver_id: Union[int, float] = raw_data.driver_id
    pickup_address: str = raw_data.pickup_address
    pickup_lat: float = raw_data.pickup_lat
    pickup_lng: float = raw_data.pickup_lng
    drop_address: str = raw_data.drop_address
    drop_lat: float = raw_data.drop_lat
    drop_lng: float = raw_data.drop_lng
    ride_category: str = raw_data.ride_category
    status: str = raw_data.status
    fare_estimate: float = raw_data.fare_estimate
    fare_final: float = raw_data.fare_final
    distance_km: float = raw_data.distance_km
    duration_min: Union[int, float] = raw_data.duration_min
    is_sos_triggered: Union[int, float] = raw_data.is_sos_triggered
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "drop_lat": drop_lat,
        "drop_lng": drop_lng,
        "rider_id": rider_id,
        "driver_id": driver_id,
        "fare_final": fare_final,
        "pickup_lat": pickup_lat,
        "pickup_lng": pickup_lng,
        "distance_km": distance_km,
        "drop_address": drop_address,
        "duration_min": duration_min,
        "created_at_dt": created_at_dt,
        "fare_estimate": fare_estimate,
        "ride_category": ride_category,
        "started_at_dt": started_at_dt,
        "pickup_address": pickup_address,
        "completed_at_dt": completed_at_dt,
        "is_sos_triggered": is_sos_triggered,
    }
    new_rides = models.Rides(**record_to_be_added)
    db.add(new_rides)
    db.commit()
    db.refresh(new_rides)
    rides_inserted_record = new_rides.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_inserted_record": rides_inserted_record},
    }
    return res


async def put_rides_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRidesId,
):
    id: str = raw_data.id
    rider_id: Union[int, float] = raw_data.rider_id
    driver_id: Union[int, float] = raw_data.driver_id
    pickup_address: str = raw_data.pickup_address
    pickup_lat: float = raw_data.pickup_lat
    pickup_lng: float = raw_data.pickup_lng
    drop_address: str = raw_data.drop_address
    drop_lat: float = raw_data.drop_lat
    drop_lng: float = raw_data.drop_lng
    ride_category: str = raw_data.ride_category
    status: str = raw_data.status
    fare_estimate: float = raw_data.fare_estimate
    fare_final: float = raw_data.fare_final
    distance_km: float = raw_data.distance_km
    duration_min: Union[int, float] = raw_data.duration_min
    is_sos_triggered: Union[int, float] = raw_data.is_sos_triggered
    started_at_dt: str = convert_to_datetime(raw_data.started_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))
    rides_edited_record = query.first()

    if rides_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "drop_lat": drop_lat,
            "drop_lng": drop_lng,
            "rider_id": rider_id,
            "driver_id": driver_id,
            "fare_final": fare_final,
            "pickup_lat": pickup_lat,
            "pickup_lng": pickup_lng,
            "distance_km": distance_km,
            "drop_address": drop_address,
            "duration_min": duration_min,
            "created_at_dt": created_at_dt,
            "fare_estimate": fare_estimate,
            "ride_category": ride_category,
            "started_at_dt": started_at_dt,
            "pickup_address": pickup_address,
            "completed_at_dt": completed_at_dt,
            "is_sos_triggered": is_sos_triggered,
        }.items():
            setattr(rides_edited_record, key, value)

        db.commit()

        db.refresh(rides_edited_record)

        rides_edited_record = (
            rides_edited_record.to_dict()
            if hasattr(rides_edited_record, "to_dict")
            else vars(rides_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_edited_record": rides_edited_record},
    }
    return res


async def delete_rides_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Rides)
    query = query.filter(and_(models.Rides.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        rides_deleted = record_to_delete.to_dict()
    else:
        rides_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"rides_deleted": rides_deleted},
    }
    return res


async def get_drivers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))

    drivers_one = query.first()

    drivers_one = (
        (
            drivers_one.to_dict()
            if hasattr(drivers_one, "to_dict")
            else vars(drivers_one)
        )
        if drivers_one
        else drivers_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_one": drivers_one},
    }
    return res


async def post_drivers(
    request: Request,
    db: Session,
    raw_data: schemas.PostDrivers,
):
    user_id: Union[int, float] = raw_data.user_id
    vehicle_type: str = raw_data.vehicle_type
    vehicle_number: str = raw_data.vehicle_number
    vehicle_model: str = raw_data.vehicle_model
    license_number: str = raw_data.license_number
    is_verified: Union[int, float] = raw_data.is_verified
    is_online: Union[int, float] = raw_data.is_online
    current_lat: float = raw_data.current_lat
    current_lng: float = raw_data.current_lng
    rating_avg: float = raw_data.rating_avg
    total_rides: Union[int, float] = raw_data.total_rides
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "is_online": is_online,
        "rating_avg": rating_avg,
        "current_lat": current_lat,
        "current_lng": current_lng,
        "is_verified": is_verified,
        "total_rides": total_rides,
        "vehicle_type": vehicle_type,
        "updated_at_dt": updated_at_dt,
        "vehicle_model": vehicle_model,
        "license_number": license_number,
        "vehicle_number": vehicle_number,
    }
    new_drivers = models.Drivers(**record_to_be_added)
    db.add(new_drivers)
    db.commit()
    db.refresh(new_drivers)
    drivers_inserted_record = new_drivers.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_inserted_record": drivers_inserted_record},
    }
    return res


async def put_drivers_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriversId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    vehicle_type: str = raw_data.vehicle_type
    vehicle_number: str = raw_data.vehicle_number
    vehicle_model: str = raw_data.vehicle_model
    license_number: str = raw_data.license_number
    is_verified: Union[int, float] = raw_data.is_verified
    is_online: Union[int, float] = raw_data.is_online
    current_lat: float = raw_data.current_lat
    current_lng: float = raw_data.current_lng
    rating_avg: float = raw_data.rating_avg
    total_rides: Union[int, float] = raw_data.total_rides
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))
    drivers_edited_record = query.first()

    if drivers_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "is_online": is_online,
            "rating_avg": rating_avg,
            "current_lat": current_lat,
            "current_lng": current_lng,
            "is_verified": is_verified,
            "total_rides": total_rides,
            "vehicle_type": vehicle_type,
            "updated_at_dt": updated_at_dt,
            "vehicle_model": vehicle_model,
            "license_number": license_number,
            "vehicle_number": vehicle_number,
        }.items():
            setattr(drivers_edited_record, key, value)

        db.commit()

        db.refresh(drivers_edited_record)

        drivers_edited_record = (
            drivers_edited_record.to_dict()
            if hasattr(drivers_edited_record, "to_dict")
            else vars(drivers_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_edited_record": drivers_edited_record},
    }
    return res


async def delete_drivers_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Drivers)
    query = query.filter(and_(models.Drivers.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        drivers_deleted = record_to_delete.to_dict()
    else:
        drivers_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"drivers_deleted": drivers_deleted},
    }
    return res


async def get_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    sos_events_one = query.first()

    sos_events_one = (
        (
            sos_events_one.to_dict()
            if hasattr(sos_events_one, "to_dict")
            else vars(sos_events_one)
        )
        if sos_events_one
        else sos_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_one": sos_events_one},
    }
    return res


async def post_sos_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostSosEvents,
):
    ride_id: Union[int, float] = raw_data.ride_id
    triggered_by_user_id: Union[int, float] = raw_data.triggered_by_user_id
    trigger_lat: float = raw_data.trigger_lat
    trigger_lng: float = raw_data.trigger_lng
    sms_sent_count: Union[int, float] = raw_data.sms_sent_count
    is_resolved: Union[int, float] = raw_data.is_resolved
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    admin_notes: str = raw_data.admin_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "ride_id": ride_id,
        "admin_notes": admin_notes,
        "is_resolved": is_resolved,
        "trigger_lat": trigger_lat,
        "trigger_lng": trigger_lng,
        "created_at_dt": created_at_dt,
        "resolved_at_dt": resolved_at_dt,
        "sms_sent_count": sms_sent_count,
        "triggered_by_user_id": triggered_by_user_id,
    }
    new_sos_events = models.SosEvents(**record_to_be_added)
    db.add(new_sos_events)
    db.commit()
    db.refresh(new_sos_events)
    sos_events_inserted_record = new_sos_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_inserted_record": sos_events_inserted_record},
    }
    return res


async def put_sos_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSosEventsId,
):
    id: str = raw_data.id
    ride_id: Union[int, float] = raw_data.ride_id
    triggered_by_user_id: Union[int, float] = raw_data.triggered_by_user_id
    trigger_lat: float = raw_data.trigger_lat
    trigger_lng: float = raw_data.trigger_lng
    sms_sent_count: Union[int, float] = raw_data.sms_sent_count
    is_resolved: Union[int, float] = raw_data.is_resolved
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    admin_notes: str = raw_data.admin_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))
    sos_events_edited_record = query.first()

    if sos_events_edited_record:
        for key, value in {
            "id": id,
            "ride_id": ride_id,
            "admin_notes": admin_notes,
            "is_resolved": is_resolved,
            "trigger_lat": trigger_lat,
            "trigger_lng": trigger_lng,
            "created_at_dt": created_at_dt,
            "resolved_at_dt": resolved_at_dt,
            "sms_sent_count": sms_sent_count,
            "triggered_by_user_id": triggered_by_user_id,
        }.items():
            setattr(sos_events_edited_record, key, value)

        db.commit()

        db.refresh(sos_events_edited_record)

        sos_events_edited_record = (
            sos_events_edited_record.to_dict()
            if hasattr(sos_events_edited_record, "to_dict")
            else vars(sos_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_edited_record": sos_events_edited_record},
    }
    return res


async def delete_sos_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosEvents)
    query = query.filter(and_(models.SosEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sos_events_deleted = record_to_delete.to_dict()
    else:
        sos_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_events_deleted": sos_events_deleted},
    }
    return res


async def delete_driver_incentives_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverIncentives)
    query = query.filter(and_(models.DriverIncentives.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        driver_incentives_deleted = record_to_delete.to_dict()
    else:
        driver_incentives_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_incentives_deleted": driver_incentives_deleted},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    profile_photo: str = raw_data.profile_photo
    wallet_balance: float = raw_data.wallet_balance
    referral_code: str = raw_data.referral_code
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "user_id": user_id,
        "profile_photo": profile_photo,
        "referral_code": referral_code,
        "updated_at_dt": updated_at_dt,
        "wallet_balance": wallet_balance,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    profile_photo: str = raw_data.profile_photo
    wallet_balance: float = raw_data.wallet_balance
    referral_code: str = raw_data.referral_code
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "phone": phone,
            "user_id": user_id,
            "profile_photo": profile_photo,
            "referral_code": referral_code,
            "updated_at_dt": updated_at_dt,
            "wallet_balance": wallet_balance,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_emergency_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmergencyContacts)
    query = query.filter(and_(models.EmergencyContacts.id == id))

    emergency_contacts_one = query.first()

    emergency_contacts_one = (
        (
            emergency_contacts_one.to_dict()
            if hasattr(emergency_contacts_one, "to_dict")
            else vars(emergency_contacts_one)
        )
        if emergency_contacts_one
        else emergency_contacts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_one": emergency_contacts_one},
    }
    return res


async def post_emergency_contacts(
    request: Request,
    db: Session,
    raw_data: schemas.PostEmergencyContacts,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    relationship: str = raw_data.relationship
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "phone": phone,
        "user_id": user_id,
        "relationship": relationship,
        "created_at_dt": created_at_dt,
    }
    new_emergency_contacts = models.EmergencyContacts(**record_to_be_added)
    db.add(new_emergency_contacts)
    db.commit()
    db.refresh(new_emergency_contacts)
    emergency_contacts_inserted_record = new_emergency_contacts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "emergency_contacts_inserted_record": emergency_contacts_inserted_record
        },
    }
    return res


async def put_emergency_contacts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEmergencyContactsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    phone: str = raw_data.phone
    relationship: str = raw_data.relationship
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.EmergencyContacts)
    query = query.filter(and_(models.EmergencyContacts.id == id))
    emergency_contacts_edited_record = query.first()

    if emergency_contacts_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "phone": phone,
            "user_id": user_id,
            "relationship": relationship,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(emergency_contacts_edited_record, key, value)

        db.commit()

        db.refresh(emergency_contacts_edited_record)

        emergency_contacts_edited_record = (
            emergency_contacts_edited_record.to_dict()
            if hasattr(emergency_contacts_edited_record, "to_dict")
            else vars(emergency_contacts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_edited_record": emergency_contacts_edited_record},
    }
    return res


async def delete_emergency_contacts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EmergencyContacts)
    query = query.filter(and_(models.EmergencyContacts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        emergency_contacts_deleted = record_to_delete.to_dict()
    else:
        emergency_contacts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"emergency_contacts_deleted": emergency_contacts_deleted},
    }
    return res


async def get_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCodes)
    query = query.filter(and_(models.PromoCodes.id == id))

    promo_codes_one = query.first()

    promo_codes_one = (
        (
            promo_codes_one.to_dict()
            if hasattr(promo_codes_one, "to_dict")
            else vars(promo_codes_one)
        )
        if promo_codes_one
        else promo_codes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_one": promo_codes_one},
    }
    return res


async def post_promo_codes(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromoCodes,
):
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    max_discount_cap: float = raw_data.max_discount_cap
    min_fare_required: float = raw_data.min_fare_required
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "code": code,
        "is_active": is_active,
        "usage_count": usage_count,
        "usage_limit": usage_limit,
        "created_at_dt": created_at_dt,
        "discount_type": discount_type,
        "valid_from_dt": valid_from_dt,
        "discount_value": discount_value,
        "valid_until_dt": valid_until_dt,
        "max_discount_cap": max_discount_cap,
        "min_fare_required": min_fare_required,
    }
    new_promo_codes = models.PromoCodes(**record_to_be_added)
    db.add(new_promo_codes)
    db.commit()
    db.refresh(new_promo_codes)
    promo_codes_inserted_record = new_promo_codes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_inserted_record": promo_codes_inserted_record},
    }
    return res


async def put_promo_codes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromoCodesId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    max_discount_cap: float = raw_data.max_discount_cap
    min_fare_required: float = raw_data.min_fare_required
    usage_limit: Union[int, float] = raw_data.usage_limit
    usage_count: Union[int, float] = raw_data.usage_count
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PromoCodes)
    query = query.filter(and_(models.PromoCodes.id == id))
    promo_codes_edited_record = query.first()

    if promo_codes_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "is_active": is_active,
            "usage_count": usage_count,
            "usage_limit": usage_limit,
            "created_at_dt": created_at_dt,
            "discount_type": discount_type,
            "valid_from_dt": valid_from_dt,
            "discount_value": discount_value,
            "valid_until_dt": valid_until_dt,
            "max_discount_cap": max_discount_cap,
            "min_fare_required": min_fare_required,
        }.items():
            setattr(promo_codes_edited_record, key, value)

        db.commit()

        db.refresh(promo_codes_edited_record)

        promo_codes_edited_record = (
            promo_codes_edited_record.to_dict()
            if hasattr(promo_codes_edited_record, "to_dict")
            else vars(promo_codes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_edited_record": promo_codes_edited_record},
    }
    return res


async def delete_promo_codes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCodes)
    query = query.filter(and_(models.PromoCodes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promo_codes_deleted = record_to_delete.to_dict()
    else:
        promo_codes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_codes_deleted": promo_codes_deleted},
    }
    return res


async def get_driver_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverDocuments)
    query = query.filter(and_(models.DriverDocuments.id == id))

    driver_documents_one = query.first()

    driver_documents_one = (
        (
            driver_documents_one.to_dict()
            if hasattr(driver_documents_one, "to_dict")
            else vars(driver_documents_one)
        )
        if driver_documents_one
        else driver_documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_one": driver_documents_one},
    }
    return res


async def post_driver_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostDriverDocuments,
):
    driver_id: Union[int, float] = raw_data.driver_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    verification_status: str = raw_data.verification_status
    rejection_reason: str = raw_data.rejection_reason
    verified_at_dt: str = convert_to_datetime(raw_data.verified_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "driver_id": driver_id,
        "document_url": document_url,
        "created_at_dt": created_at_dt,
        "document_type": document_type,
        "verified_at_dt": verified_at_dt,
        "rejection_reason": rejection_reason,
        "verification_status": verification_status,
    }
    new_driver_documents = models.DriverDocuments(**record_to_be_added)
    db.add(new_driver_documents)
    db.commit()
    db.refresh(new_driver_documents)
    driver_documents_inserted_record = new_driver_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_inserted_record": driver_documents_inserted_record},
    }
    return res


async def put_driver_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDriverDocumentsId,
):
    id: str = raw_data.id
    driver_id: Union[int, float] = raw_data.driver_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    verification_status: str = raw_data.verification_status
    rejection_reason: str = raw_data.rejection_reason
    verified_at_dt: str = convert_to_datetime(raw_data.verified_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DriverDocuments)
    query = query.filter(and_(models.DriverDocuments.id == id))
    driver_documents_edited_record = query.first()

    if driver_documents_edited_record:
        for key, value in {
            "id": id,
            "driver_id": driver_id,
            "document_url": document_url,
            "created_at_dt": created_at_dt,
            "document_type": document_type,
            "verified_at_dt": verified_at_dt,
            "rejection_reason": rejection_reason,
            "verification_status": verification_status,
        }.items():
            setattr(driver_documents_edited_record, key, value)

        db.commit()

        db.refresh(driver_documents_edited_record)

        driver_documents_edited_record = (
            driver_documents_edited_record.to_dict()
            if hasattr(driver_documents_edited_record, "to_dict")
            else vars(driver_documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_edited_record": driver_documents_edited_record},
    }
    return res


async def delete_driver_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DriverDocuments)
    query = query.filter(and_(models.DriverDocuments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        driver_documents_deleted = record_to_delete.to_dict()
    else:
        driver_documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"driver_documents_deleted": driver_documents_deleted},
    }
    return res


async def get_saved_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedAddresses)
    query = query.filter(and_(models.SavedAddresses.id == id))

    saved_addresses_one = query.first()

    saved_addresses_one = (
        (
            saved_addresses_one.to_dict()
            if hasattr(saved_addresses_one, "to_dict")
            else vars(saved_addresses_one)
        )
        if saved_addresses_one
        else saved_addresses_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_one": saved_addresses_one},
    }
    return res


async def post_saved_addresses(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedAddresses,
):
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    address: str = raw_data.address
    lat: float = raw_data.lat
    lng: float = raw_data.lng
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "lat": lat,
        "lng": lng,
        "label": label,
        "address": address,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_saved_addresses = models.SavedAddresses(**record_to_be_added)
    db.add(new_saved_addresses)
    db.commit()
    db.refresh(new_saved_addresses)
    saved_addresses_inserted_record = new_saved_addresses.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_inserted_record": saved_addresses_inserted_record},
    }
    return res


async def put_saved_addresses_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedAddressesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    label: str = raw_data.label
    address: str = raw_data.address
    lat: float = raw_data.lat
    lng: float = raw_data.lng
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SavedAddresses)
    query = query.filter(and_(models.SavedAddresses.id == id))
    saved_addresses_edited_record = query.first()

    if saved_addresses_edited_record:
        for key, value in {
            "id": id,
            "lat": lat,
            "lng": lng,
            "label": label,
            "address": address,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(saved_addresses_edited_record, key, value)

        db.commit()

        db.refresh(saved_addresses_edited_record)

        saved_addresses_edited_record = (
            saved_addresses_edited_record.to_dict()
            if hasattr(saved_addresses_edited_record, "to_dict")
            else vars(saved_addresses_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_edited_record": saved_addresses_edited_record},
    }
    return res


async def delete_saved_addresses_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedAddresses)
    query = query.filter(and_(models.SavedAddresses.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_addresses_deleted = record_to_delete.to_dict()
    else:
        saved_addresses_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_addresses_deleted": saved_addresses_deleted},
    }
    return res


async def get_support_tickets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportTickets)
    query = query.filter(and_(models.SupportTickets.id == id))

    support_tickets_one = query.first()

    support_tickets_one = (
        (
            support_tickets_one.to_dict()
            if hasattr(support_tickets_one, "to_dict")
            else vars(support_tickets_one)
        )
        if support_tickets_one
        else support_tickets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_one": support_tickets_one},
    }
    return res


async def post_support_tickets(
    request: Request,
    db: Session,
    raw_data: schemas.PostSupportTickets,
):
    raised_by_user_id: Union[int, float] = raw_data.raised_by_user_id
    ride_id: Union[int, float] = raw_data.ride_id
    category: str = raw_data.category
    description: str = raw_data.description
    status: str = raw_data.status
    resolved_by_admin_id: Union[int, float] = raw_data.resolved_by_admin_id
    resolution_notes: str = raw_data.resolution_notes
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "ride_id": ride_id,
        "category": category,
        "description": description,
        "created_at_dt": created_at_dt,
        "resolved_at_dt": resolved_at_dt,
        "resolution_notes": resolution_notes,
        "raised_by_user_id": raised_by_user_id,
        "resolved_by_admin_id": resolved_by_admin_id,
    }
    new_support_tickets = models.SupportTickets(**record_to_be_added)
    db.add(new_support_tickets)
    db.commit()
    db.refresh(new_support_tickets)
    support_tickets_inserted_record = new_support_tickets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_inserted_record": support_tickets_inserted_record},
    }
    return res


async def put_support_tickets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSupportTicketsId,
):
    id: str = raw_data.id
    raised_by_user_id: Union[int, float] = raw_data.raised_by_user_id
    ride_id: Union[int, float] = raw_data.ride_id
    category: str = raw_data.category
    description: str = raw_data.description
    status: str = raw_data.status
    resolved_by_admin_id: Union[int, float] = raw_data.resolved_by_admin_id
    resolution_notes: str = raw_data.resolution_notes
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SupportTickets)
    query = query.filter(and_(models.SupportTickets.id == id))
    support_tickets_edited_record = query.first()

    if support_tickets_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "ride_id": ride_id,
            "category": category,
            "description": description,
            "created_at_dt": created_at_dt,
            "resolved_at_dt": resolved_at_dt,
            "resolution_notes": resolution_notes,
            "raised_by_user_id": raised_by_user_id,
            "resolved_by_admin_id": resolved_by_admin_id,
        }.items():
            setattr(support_tickets_edited_record, key, value)

        db.commit()

        db.refresh(support_tickets_edited_record)

        support_tickets_edited_record = (
            support_tickets_edited_record.to_dict()
            if hasattr(support_tickets_edited_record, "to_dict")
            else vars(support_tickets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_edited_record": support_tickets_edited_record},
    }
    return res


async def delete_support_tickets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportTickets)
    query = query.filter(and_(models.SupportTickets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        support_tickets_deleted = record_to_delete.to_dict()
    else:
        support_tickets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_tickets_deleted": support_tickets_deleted},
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
            """1F6SIJCz3xXLjWcB879M6nmqUJii6naJhQGDB71PtQY=""",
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
