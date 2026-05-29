from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DriverDocuments(BaseModel):
    driver_id: int
    document_type: str
    document_url: str
    verification_status: str
    rejection_reason: Optional[str]=None
    verified_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDriverDocuments(BaseModel):
    driver_id: int
    document_type: str
    document_url: str
    verification_status: str
    rejection_reason: Optional[str]=None
    verified_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DriverEarnings(BaseModel):
    driver_id: int
    ride_id: int
    gross_fare: float
    platform_commission: float
    net_earning: float
    payout_status: str
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDriverEarnings(BaseModel):
    driver_id: int
    ride_id: int
    gross_fare: float
    platform_commission: float
    net_earning: float
    payout_status: str
    paid_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class DriverIncentives(BaseModel):
    driver_id: int
    incentive_type: str
    target_rides: Optional[Union[int, float]]=None
    bonus_amount: float
    is_achieved: Optional[Union[int, float]]=None
    achieved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadDriverIncentives(BaseModel):
    driver_id: int
    incentive_type: str
    target_rides: Optional[Union[int, float]]=None
    bonus_amount: float
    is_achieved: Optional[Union[int, float]]=None
    achieved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Drivers(BaseModel):
    user_id: int
    vehicle_type: str
    vehicle_number: str
    vehicle_model: Optional[str]=None
    license_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    is_online: Optional[Union[int, float]]=None
    current_lat: Optional[float]=None
    current_lng: Optional[float]=None
    rating_avg: Optional[float]=None
    total_rides: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None


class ReadDrivers(BaseModel):
    user_id: int
    vehicle_type: str
    vehicle_number: str
    vehicle_model: Optional[str]=None
    license_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    is_online: Optional[Union[int, float]]=None
    current_lat: Optional[float]=None
    current_lng: Optional[float]=None
    rating_avg: Optional[float]=None
    total_rides: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class EmergencyContacts(BaseModel):
    user_id: int
    name: str
    phone: str
    relationship: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadEmergencyContacts(BaseModel):
    user_id: int
    name: str
    phone: str
    relationship: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FareConfigs(BaseModel):
    ride_category: str
    base_fare: float
    per_km_rate: float
    per_min_rate: float
    surge_cap_multiplier: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadFareConfigs(BaseModel):
    ride_category: str
    base_fare: float
    per_km_rate: float
    per_min_rate: float
    surge_cap_multiplier: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    updated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: str
    is_read: Optional[Union[int, float]]=None
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    notification_type: str
    title: str
    body: str
    is_read: Optional[Union[int, float]]=None
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    ride_id: int
    amount: float
    method: str
    status: str
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    ride_id: int
    amount: float
    method: str
    status: str
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    wallet_balance: Optional[float]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    wallet_balance: Optional[float]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PromoCodes(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    max_discount_cap: Optional[float]=None
    min_fare_required: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: Any
    valid_until_dt: Any
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadPromoCodes(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    max_discount_cap: Optional[float]=None
    min_fare_required: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: Any
    valid_until_dt: Any
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PromoRedemptions(BaseModel):
    promo_code_id: int
    user_id: int
    ride_id: int
    discount_applied: float
    created_at_dt: Optional[Any]=None


class ReadPromoRedemptions(BaseModel):
    promo_code_id: int
    user_id: int
    ride_id: int
    discount_applied: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Referrals(BaseModel):
    referrer_user_id: int
    referred_user_id: int
    wallet_credit_amount: float
    is_credited: Optional[Union[int, float]]=None
    credited_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadReferrals(BaseModel):
    referrer_user_id: int
    referred_user_id: int
    wallet_credit_amount: float
    is_credited: Optional[Union[int, float]]=None
    credited_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RideRatings(BaseModel):
    ride_id: int
    rider_id: int
    driver_id: int
    rider_to_driver_score: Optional[Union[int, float]]=None
    driver_to_rider_score: Optional[Union[int, float]]=None
    rider_comment: Optional[str]=None
    driver_comment: Optional[str]=None
    is_flagged: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadRideRatings(BaseModel):
    ride_id: int
    rider_id: int
    driver_id: int
    rider_to_driver_score: Optional[Union[int, float]]=None
    driver_to_rider_score: Optional[Union[int, float]]=None
    rider_comment: Optional[str]=None
    driver_comment: Optional[str]=None
    is_flagged: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Rides(BaseModel):
    rider_id: int
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str
    pickup_lat: float
    pickup_lng: float
    drop_address: str
    drop_lat: float
    drop_lng: float
    ride_category: str
    status: str
    fare_estimate: Optional[float]=None
    fare_final: Optional[float]=None
    distance_km: Optional[float]=None
    duration_min: Optional[Union[int, float]]=None
    is_sos_triggered: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadRides(BaseModel):
    rider_id: int
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str
    pickup_lat: float
    pickup_lng: float
    drop_address: str
    drop_lat: float
    drop_lng: float
    ride_category: str
    status: str
    fare_estimate: Optional[float]=None
    fare_final: Optional[float]=None
    distance_km: Optional[float]=None
    duration_min: Optional[Union[int, float]]=None
    is_sos_triggered: Optional[Union[int, float]]=None
    started_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedAddresses(BaseModel):
    user_id: int
    label: str
    address: str
    lat: float
    lng: float
    created_at_dt: Optional[Any]=None


class ReadSavedAddresses(BaseModel):
    user_id: int
    label: str
    address: str
    lat: float
    lng: float
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SosEvents(BaseModel):
    ride_id: int
    triggered_by_user_id: int
    trigger_lat: Optional[float]=None
    trigger_lng: Optional[float]=None
    sms_sent_count: Optional[Union[int, float]]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[Any]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSosEvents(BaseModel):
    ride_id: int
    triggered_by_user_id: int
    trigger_lat: Optional[float]=None
    trigger_lng: Optional[float]=None
    sms_sent_count: Optional[Union[int, float]]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[Any]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SupportTickets(BaseModel):
    raised_by_user_id: int
    ride_id: Optional[Union[int, float]]=None
    category: str
    description: str
    status: str
    resolved_by_admin_id: Optional[Union[int, float]]=None
    resolution_notes: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSupportTickets(BaseModel):
    raised_by_user_id: int
    ride_id: Optional[Union[int, float]]=None
    category: str
    description: str
    status: str
    resolved_by_admin_id: Optional[Union[int, float]]=None
    resolution_notes: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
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


class WalletTransactions(BaseModel):
    user_id: int
    transaction_type: str
    amount: float
    balance_after: float
    reference_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadWalletTransactions(BaseModel):
    user_id: int
    transaction_type: str
    amount: float
    balance_after: float
    reference_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostDriverIncentives(BaseModel):
    driver_id: int = Field(...)
    incentive_type: str = Field(..., max_length=50)
    target_rides: Optional[int]=None
    bonus_amount: Any = Field(...)
    is_achieved: Optional[int]=None
    achieved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriverIncentivesId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_id: int = Field(...)
    incentive_type: str = Field(..., max_length=50)
    target_rides: Optional[int]=None
    bonus_amount: Any = Field(...)
    is_achieved: Optional[int]=None
    achieved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDriverEarnings(BaseModel):
    driver_id: int = Field(...)
    ride_id: int = Field(...)
    gross_fare: Any = Field(...)
    platform_commission: Any = Field(...)
    net_earning: Any = Field(...)
    payout_status: str = Field(..., max_length=20)
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriverEarningsId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_id: int = Field(...)
    ride_id: int = Field(...)
    gross_fare: Any = Field(...)
    platform_commission: Any = Field(...)
    net_earning: Any = Field(...)
    payout_status: str = Field(..., max_length=20)
    paid_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromoRedemptions(BaseModel):
    promo_code_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    discount_applied: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromoRedemptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    promo_code_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    ride_id: Union[int, float] = Field(...)
    discount_applied: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReferrals(BaseModel):
    referrer_user_id: Union[int, float] = Field(...)
    referred_user_id: Union[int, float] = Field(...)
    wallet_credit_amount: Any = Field(...)
    is_credited: Optional[Union[int, float]]=None
    credited_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReferralsId(BaseModel):
    id: str = Field(..., max_length=100)
    referrer_user_id: Union[int, float] = Field(...)
    referred_user_id: Union[int, float] = Field(...)
    wallet_credit_amount: Any = Field(...)
    is_credited: Optional[Union[int, float]]=None
    credited_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWalletTransactions(BaseModel):
    user_id: Union[int, float] = Field(...)
    transaction_type: str = Field(..., max_length=30)
    amount: Any = Field(...)
    balance_after: Any = Field(...)
    reference_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWalletTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    transaction_type: str = Field(..., max_length=30)
    amount: Any = Field(...)
    balance_after: Any = Field(...)
    reference_id: Optional[Union[int, float]]=None
    description: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notification_type: str = Field(..., max_length=50)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    is_read: Optional[Union[int, float]]=None
    ride_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFareConfigs(BaseModel):
    ride_category: str = Field(..., max_length=20)
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    per_min_rate: Any = Field(...)
    surge_cap_multiplier: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFareConfigsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_category: str = Field(..., max_length=20)
    base_fare: Any = Field(...)
    per_km_rate: Any = Field(...)
    per_min_rate: Any = Field(...)
    surge_cap_multiplier: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    ride_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    method: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    method: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    transaction_ref: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRideRatings(BaseModel):
    ride_id: Union[int, float] = Field(...)
    rider_id: Union[int, float] = Field(...)
    driver_id: Union[int, float] = Field(...)
    rider_to_driver_score: Optional[Union[int, float]]=None
    driver_to_rider_score: Optional[Union[int, float]]=None
    rider_comment: Optional[str]=None
    driver_comment: Optional[str]=None
    is_flagged: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRideRatingsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    rider_id: Union[int, float] = Field(...)
    driver_id: Union[int, float] = Field(...)
    rider_to_driver_score: Optional[Union[int, float]]=None
    driver_to_rider_score: Optional[Union[int, float]]=None
    rider_comment: Optional[str]=None
    driver_comment: Optional[str]=None
    is_flagged: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRides(BaseModel):
    rider_id: Union[int, float] = Field(...)
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str = Field(..., max_length=100)
    pickup_lat: Any = Field(...)
    pickup_lng: Any = Field(...)
    drop_address: str = Field(..., max_length=100)
    drop_lat: Any = Field(...)
    drop_lng: Any = Field(...)
    ride_category: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    fare_estimate: Optional[Any]=None
    fare_final: Optional[Any]=None
    distance_km: Optional[Any]=None
    duration_min: Optional[Union[int, float]]=None
    is_sos_triggered: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRidesId(BaseModel):
    id: str = Field(..., max_length=100)
    rider_id: Union[int, float] = Field(...)
    driver_id: Optional[Union[int, float]]=None
    pickup_address: str = Field(..., max_length=100)
    pickup_lat: Any = Field(...)
    pickup_lng: Any = Field(...)
    drop_address: str = Field(..., max_length=100)
    drop_lat: Any = Field(...)
    drop_lng: Any = Field(...)
    ride_category: str = Field(..., max_length=20)
    status: str = Field(..., max_length=20)
    fare_estimate: Optional[Any]=None
    fare_final: Optional[Any]=None
    distance_km: Optional[Any]=None
    duration_min: Optional[Union[int, float]]=None
    is_sos_triggered: Optional[Union[int, float]]=None
    started_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDrivers(BaseModel):
    user_id: Union[int, float] = Field(...)
    vehicle_type: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_model: Optional[str]=None
    license_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    is_online: Optional[Union[int, float]]=None
    current_lat: Optional[Any]=None
    current_lng: Optional[Any]=None
    rating_avg: Optional[Any]=None
    total_rides: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriversId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    vehicle_type: str = Field(..., max_length=20)
    vehicle_number: str = Field(..., max_length=20)
    vehicle_model: Optional[str]=None
    license_number: Optional[str]=None
    is_verified: Optional[Union[int, float]]=None
    is_online: Optional[Union[int, float]]=None
    current_lat: Optional[Any]=None
    current_lng: Optional[Any]=None
    rating_avg: Optional[Any]=None
    total_rides: Optional[Union[int, float]]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSosEvents(BaseModel):
    ride_id: Union[int, float] = Field(...)
    triggered_by_user_id: Union[int, float] = Field(...)
    trigger_lat: Optional[Any]=None
    trigger_lng: Optional[Any]=None
    sms_sent_count: Optional[Union[int, float]]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSosEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    ride_id: Union[int, float] = Field(...)
    triggered_by_user_id: Union[int, float] = Field(...)
    trigger_lat: Optional[Any]=None
    trigger_lng: Optional[Any]=None
    sms_sent_count: Optional[Union[int, float]]=None
    is_resolved: Optional[Union[int, float]]=None
    resolved_at_dt: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    wallet_balance: Optional[Any]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    phone: Optional[str]=None
    profile_photo: Optional[str]=None
    wallet_balance: Optional[Any]=None
    referral_code: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEmergencyContacts(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    relationship: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEmergencyContactsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    relationship: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromoCodes(BaseModel):
    code: str = Field(..., max_length=30)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    max_discount_cap: Optional[Any]=None
    min_fare_required: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromoCodesId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=30)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    max_discount_cap: Optional[Any]=None
    min_fare_required: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    usage_count: Optional[Union[int, float]]=None
    valid_from_dt: str = Field(..., max_length=100)
    valid_until_dt: str = Field(..., max_length=100)
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDriverDocuments(BaseModel):
    driver_id: Union[int, float] = Field(...)
    document_type: str = Field(..., max_length=50)
    document_url: str = Field(..., max_length=500)
    verification_status: str = Field(..., max_length=20)
    rejection_reason: Optional[str]=None
    verified_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDriverDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    driver_id: Union[int, float] = Field(...)
    document_type: str = Field(..., max_length=50)
    document_url: str = Field(..., max_length=500)
    verification_status: str = Field(..., max_length=20)
    rejection_reason: Optional[str]=None
    verified_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedAddresses(BaseModel):
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=50)
    address: str = Field(..., max_length=100)
    lat: Any = Field(...)
    lng: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedAddressesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    label: str = Field(..., max_length=50)
    address: str = Field(..., max_length=100)
    lat: Any = Field(...)
    lng: Any = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSupportTickets(BaseModel):
    raised_by_user_id: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    category: str = Field(..., max_length=50)
    description: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    resolved_by_admin_id: Optional[Union[int, float]]=None
    resolution_notes: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSupportTicketsId(BaseModel):
    id: str = Field(..., max_length=100)
    raised_by_user_id: Union[int, float] = Field(...)
    ride_id: Optional[Union[int, float]]=None
    category: str = Field(..., max_length=50)
    description: str = Field(..., max_length=100)
    status: str = Field(..., max_length=20)
    resolved_by_admin_id: Optional[Union[int, float]]=None
    resolution_notes: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDriverIncentivesIdQueryParams(BaseModel):
    """Query parameter validation for get_driver_incentives_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriverEarningsIdQueryParams(BaseModel):
    """Query parameter validation for get_driver_earnings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriverEarningsIdQueryParams(BaseModel):
    """Query parameter validation for delete_driver_earnings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromoRedemptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_promo_redemptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromoRedemptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_promo_redemptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReferralsIdQueryParams(BaseModel):
    """Query parameter validation for get_referrals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReferralsIdQueryParams(BaseModel):
    """Query parameter validation for delete_referrals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWalletTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_wallet_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWalletTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_wallet_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFareConfigsIdQueryParams(BaseModel):
    """Query parameter validation for get_fare_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFareConfigsIdQueryParams(BaseModel):
    """Query parameter validation for delete_fare_configs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRideRatingsIdQueryParams(BaseModel):
    """Query parameter validation for get_ride_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRideRatingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ride_ratings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRidesIdQueryParams(BaseModel):
    """Query parameter validation for get_rides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRidesIdQueryParams(BaseModel):
    """Query parameter validation for delete_rides_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriversIdQueryParams(BaseModel):
    """Query parameter validation for get_drivers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriversIdQueryParams(BaseModel):
    """Query parameter validation for delete_drivers_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSosEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sos_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriverIncentivesIdQueryParams(BaseModel):
    """Query parameter validation for delete_driver_incentives_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEmergencyContactsIdQueryParams(BaseModel):
    """Query parameter validation for get_emergency_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEmergencyContactsIdQueryParams(BaseModel):
    """Query parameter validation for delete_emergency_contacts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for get_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromoCodesIdQueryParams(BaseModel):
    """Query parameter validation for delete_promo_codes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetDriverDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_driver_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDriverDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_driver_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedAddressesIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedAddressesIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_addresses_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSupportTicketsIdQueryParams(BaseModel):
    """Query parameter validation for get_support_tickets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSupportTicketsIdQueryParams(BaseModel):
    """Query parameter validation for delete_support_tickets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
