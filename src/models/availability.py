"""Pydantic models for Availability management."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class TimeSlot(BaseModel):
    booking_id: str = Field(..., alias="bookingId")
    start_time: str = Field(..., alias="startTime")  # HH:MM
    end_time: str = Field(..., alias="endTime")  # HH:MM
    vehicle_type: str = Field(..., alias="vehicleType")

    model_config = {"populate_by_name": True}


class AvailabilityCheckRequest(BaseModel):
    tour_date: str = Field(..., alias="tourDate")  # YYYY-MM-DD
    pickup_time: str = Field(..., alias="pickupTime")  # HH:MM
    estimated_hours: float = Field(..., alias="estimatedHours")
    vehicle_type: str = Field(..., alias="vehicleType")

    model_config = {"populate_by_name": True}


class AvailabilityCheckResponse(BaseModel):
    available: bool
    tour_date: str = Field(..., alias="tourDate")
    pickup_time: str = Field(..., alias="pickupTime")
    vehicle_type: str = Field(..., alias="vehicleType")
    conflicting_slots: list[TimeSlot] = Field(default_factory=list, alias="conflictingSlots")
    message: Optional[str] = None

    model_config = {"populate_by_name": True}
