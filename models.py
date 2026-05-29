from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class DriverDocuments(Base):
    __tablename__ = "driver_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_id = Column(Integer)
    document_type = Column(String)
    document_url = Column(String)
    verification_status = Column(String)
    rejection_reason = Column(String, nullable=True)
    verified_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DriverEarnings(Base):
    __tablename__ = "driver_earnings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_id = Column(Integer)
    ride_id = Column(Integer)
    gross_fare = Column(Float)
    platform_commission = Column(Float)
    net_earning = Column(Float)
    payout_status = Column(String)
    paid_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class DriverIncentives(Base):
    __tablename__ = "driver_incentives"

    id = Column(Integer, primary_key=True, autoincrement=True)
    driver_id = Column(Integer)
    incentive_type = Column(String)
    target_rides = Column(Integer, nullable=True)
    bonus_amount = Column(Float)
    is_achieved = Column(Integer, nullable=True)
    achieved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Drivers(Base):
    __tablename__ = "drivers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    vehicle_type = Column(String)
    vehicle_number = Column(String)
    vehicle_model = Column(String, nullable=True)
    license_number = Column(String, nullable=True)
    is_verified = Column(Integer, nullable=True)
    is_online = Column(Integer, nullable=True)
    current_lat = Column(Float, nullable=True)
    current_lng = Column(Float, nullable=True)
    rating_avg = Column(Float, nullable=True)
    total_rides = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class EmergencyContacts(Base):
    __tablename__ = "emergency_contacts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    phone = Column(String)
    relationship = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class FareConfigs(Base):
    __tablename__ = "fare_configs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_category = Column(String)
    base_fare = Column(Float)
    per_km_rate = Column(Float)
    per_min_rate = Column(Float)
    surge_cap_multiplier = Column(Float, nullable=True)
    is_active = Column(Integer, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    notification_type = Column(String)
    title = Column(String)
    body = Column(String)
    is_read = Column(Integer, nullable=True)
    ride_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    amount = Column(Float)
    method = Column(String)
    status = Column(String)
    transaction_ref = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    profile_photo = Column(String, nullable=True)
    wallet_balance = Column(Float, nullable=True)
    referral_code = Column(String, nullable=True)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PromoCodes(Base):
    __tablename__ = "promo_codes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String)
    discount_type = Column(String)
    discount_value = Column(Float)
    max_discount_cap = Column(Float, nullable=True)
    min_fare_required = Column(Float, nullable=True)
    usage_limit = Column(Integer, nullable=True)
    usage_count = Column(Integer, nullable=True)
    valid_from_dt = Column(DateTime, server_default=text_sql("now()"))
    valid_until_dt = Column(DateTime, server_default=text_sql("now()"))
    is_active = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PromoRedemptions(Base):
    __tablename__ = "promo_redemptions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    promo_code_id = Column(Integer)
    user_id = Column(Integer)
    ride_id = Column(Integer)
    discount_applied = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Referrals(Base):
    __tablename__ = "referrals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    referrer_user_id = Column(Integer)
    referred_user_id = Column(Integer)
    wallet_credit_amount = Column(Float)
    is_credited = Column(Integer, nullable=True)
    credited_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RideRatings(Base):
    __tablename__ = "ride_ratings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    rider_id = Column(Integer)
    driver_id = Column(Integer)
    rider_to_driver_score = Column(Integer, nullable=True)
    driver_to_rider_score = Column(Integer, nullable=True)
    rider_comment = Column(String, nullable=True)
    driver_comment = Column(String, nullable=True)
    is_flagged = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Rides(Base):
    __tablename__ = "rides"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rider_id = Column(Integer)
    driver_id = Column(Integer, nullable=True)
    pickup_address = Column(String)
    pickup_lat = Column(Float)
    pickup_lng = Column(Float)
    drop_address = Column(String)
    drop_lat = Column(Float)
    drop_lng = Column(Float)
    ride_category = Column(String)
    status = Column(String)
    fare_estimate = Column(Float, nullable=True)
    fare_final = Column(Float, nullable=True)
    distance_km = Column(Float, nullable=True)
    duration_min = Column(Integer, nullable=True)
    is_sos_triggered = Column(Integer, nullable=True)
    started_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedAddresses(Base):
    __tablename__ = "saved_addresses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    label = Column(String)
    address = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SosEvents(Base):
    __tablename__ = "sos_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ride_id = Column(Integer)
    triggered_by_user_id = Column(Integer)
    trigger_lat = Column(Float, nullable=True)
    trigger_lng = Column(Float, nullable=True)
    sms_sent_count = Column(Integer, nullable=True)
    is_resolved = Column(Integer, nullable=True)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    admin_notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SupportTickets(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    raised_by_user_id = Column(Integer)
    ride_id = Column(Integer, nullable=True)
    category = Column(String)
    description = Column(String)
    status = Column(String)
    resolved_by_admin_id = Column(Integer, nullable=True)
    resolution_notes = Column(String, nullable=True)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WalletTransactions(Base):
    __tablename__ = "wallet_transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    transaction_type = Column(String)
    amount = Column(Float)
    balance_after = Column(Float)
    reference_id = Column(Integer, nullable=True)
    description = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


