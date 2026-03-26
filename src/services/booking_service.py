"""Booking lifecycle orchestrator — create, cancel, status machine."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from aws_lambda_powertools import Logger

from dao.booking_dao import BookingDao
from exceptions.errors import InvalidStatusTransitionError, ValidationError
from models.booking import BOOKING_TRANSITIONS, Booking, BookingStatus, CreateBookingRequest
from services.event_publisher import EventPublisher

logger = Logger()


class BookingService:
    def __init__(
        self,
        dao: BookingDao | None = None,
        publisher: EventPublisher | None = None,
    ):
        self.dao = dao or BookingDao()
        self.publisher = publisher or EventPublisher()

    def create_booking(self, request: CreateBookingRequest) -> Booking:
        booking_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)

        booking = Booking(
            bookingId=booking_id,
            customerName=request.customer_name,
            customerEmail=request.customer_email,
            customerPhone=request.customer_phone,
            pickupAddress=request.pickup_address,
            pickupLatitude=request.pickup_latitude,
            pickupLongitude=request.pickup_longitude,
            destinations=request.destinations,
            vehicleType=request.vehicle_type,
            passengerCount=request.passenger_count,
            childCount=request.child_count,
            tourDate=request.tour_date,
            pickupTime=request.pickup_time,
            roundTrip=request.round_trip,
            guideRequired=request.guide_required,
            specialRequests=request.special_requests,
            status=BookingStatus.PENDING,
            totalPrice=0,
            distanceKm=0,
            estimatedHours=0,
            createdAt=now,
        )

        self.dao.create(booking)

        # Publish event (fire-and-forget)
        self.publisher.publish("BOOKING_CREATED", booking.model_dump(by_alias=True))

        return booking

    def get_booking(self, booking_id: str) -> Booking:
        return self.dao.get_by_id(booking_id)

    def list_bookings(
        self,
        email: str | None = None,
        status: str | None = None,
        date: str | None = None,
        limit: int = 20,
        next_token: Optional[dict] = None,
    ) -> tuple[list[Booking], Optional[dict]]:
        if email:
            return self.dao.query_by_customer(email, limit, next_token)
        if status:
            return self.dao.query_by_status(status, limit, next_token)
        if date:
            return self.dao.query_by_date(date, limit, next_token)
        # Default: return pending bookings
        return self.dao.query_by_status(BookingStatus.PENDING.value, limit, next_token)

    def update_status(self, booking_id: str, new_status: str) -> Booking:
        booking = self.dao.get_by_id(booking_id)
        current = BookingStatus(booking.status) if isinstance(booking.status, str) else booking.status
        target = BookingStatus(new_status)

        allowed = BOOKING_TRANSITIONS.get(current, [])
        if target not in allowed:
            raise InvalidStatusTransitionError(
                current.value, target.value, [s.value for s in allowed]
            )

        self.dao.update_status(booking_id, target.value)

        # Publish status changed event
        self.publisher.publish(
            "BOOKING_STATUS_CHANGED",
            {
                "bookingId": booking_id,
                "previousStatus": current.value,
                "newStatus": target.value,
                "customerEmail": booking.customer_email,
                "customerName": booking.customer_name,
            },
        )

        booking.status = target
        return booking

    def cancel_booking(self, booking_id: str, reason: str | None = None) -> Booking:
        booking = self.dao.get_by_id(booking_id)
        current = BookingStatus(booking.status) if isinstance(booking.status, str) else booking.status

        allowed = BOOKING_TRANSITIONS.get(current, [])
        if BookingStatus.CANCELLED not in allowed:
            raise InvalidStatusTransitionError(
                current.value, BookingStatus.CANCELLED.value, [s.value for s in allowed]
            )

        now = datetime.now(timezone.utc).isoformat()
        extra_attrs = {"cancelledAt": now}
        if reason:
            extra_attrs["cancellationReason"] = reason

        self.dao.update_status(booking_id, BookingStatus.CANCELLED.value, extra_attrs=extra_attrs)

        # Publish event
        self.publisher.publish(
            "BOOKING_STATUS_CHANGED",
            {
                "bookingId": booking_id,
                "previousStatus": current.value,
                "newStatus": BookingStatus.CANCELLED.value,
                "customerEmail": booking.customer_email,
                "customerName": booking.customer_name,
                "cancellationReason": reason,
            },
        )

        booking.status = BookingStatus.CANCELLED
        return booking
