"""Pydantic models for Booking entity."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class BookingStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


# Valid status transitions
BOOKING_TRANSITIONS: dict[BookingStatus, list[BookingStatus]] = {
    BookingStatus.PENDING: [BookingStatus.CONFIRMED, BookingStatus.CANCELLED],
    BookingStatus.CONFIRMED: [BookingStatus.IN_PROGRESS, BookingStatus.CANCELLED],
    BookingStatus.IN_PROGRESS: [BookingStatus.COMPLETED, BookingStatus.CANCELLED],
    BookingStatus.COMPLETED: [],
    BookingStatus.CANCELLED: [],
}


class Destination(BaseModel):
    attraction_id: str = Field(..., alias="attractionId")
    name: str
    latitude: float
    longitude: float
    dwell_minutes: int = Field(60, alias="dwellMinutes", ge=15, le=480)

    model_config = {"populate_by_name": True}


class CreateBookingRequest(BaseModel):
    customer_name: str = Field(..., alias="customerName", min_length=2, max_length=200)
    customer_email: str = Field(..., alias="customerEmail")
    customer_phone: str = Field(..., alias="customerPhone")
    pickup_address: str = Field(..., alias="pickupAddress")
    pickup_latitude: Optional[float] = Field(None, alias="pickupLatitude")
    pickup_longitude: Optional[float] = Field(None, alias="pickupLongitude")
    destinations: list[Destination] = Field(..., min_length=1, max_length=10)
    vehicle_type: Optional[str] = Field(None, alias="vehicleType")
    passenger_count: Optional[int] = Field(None, alias="passengerCount", ge=1, le=20)
    child_count: int = Field(0, alias="childCount", ge=0, le=10)
    tour_date: str = Field(..., alias="tourDate")  # YYYY-MM-DD
    pickup_time: str = Field(..., alias="pickupTime")  # HH:MM
    round_trip: bool = Field(False, alias="roundTrip")
    guide_required: bool = Field(False, alias="guideRequired")
    special_requests: Optional[str] = Field(None, alias="specialRequests", max_length=1000)

    model_config = {"populate_by_name": True}


class Booking(BaseModel):
    booking_id: str = Field(..., alias="bookingId")
    customer_name: str = Field(..., alias="customerName")
    customer_email: str = Field(..., alias="customerEmail")
    customer_phone: str = Field(..., alias="customerPhone")
    pickup_address: str = Field(..., alias="pickupAddress")
    pickup_latitude: Optional[float] = Field(None, alias="pickupLatitude")
    pickup_longitude: Optional[float] = Field(None, alias="pickupLongitude")
    destinations: list[Destination]
    vehicle_type: Optional[str] = Field(None, alias="vehicleType")
    passenger_count: Optional[int] = Field(None, alias="passengerCount")
    child_count: int = Field(0, alias="childCount")
    tour_date: str = Field(..., alias="tourDate")
    pickup_time: str = Field(..., alias="pickupTime")
    round_trip: bool = Field(False, alias="roundTrip")
    guide_required: bool = Field(False, alias="guideRequired")
    special_requests: Optional[str] = Field(None, alias="specialRequests")
    status: BookingStatus = BookingStatus.PENDING
    total_price: int = Field(0, alias="totalPrice")
    distance_km: float = Field(0, alias="distanceKm")
    estimated_hours: float = Field(0, alias="estimatedHours")
    price_breakdown: Optional[dict] = Field(default_factory=dict, alias="priceBreakdown")
    created_at: Optional[datetime] = Field(None, alias="createdAt")
    updated_at: Optional[datetime] = Field(None, alias="updatedAt")
    cancelled_at: Optional[datetime] = Field(None, alias="cancelledAt")
    cancellation_reason: Optional[str] = Field(None, alias="cancellationReason")

    model_config = {"populate_by_name": True}
