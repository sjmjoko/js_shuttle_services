"""Availability management — conflict detection and slot reservation."""

from __future__ import annotations

from datetime import datetime, timedelta

from dao.availability_dao import AvailabilityDao
from models.availability import AvailabilityCheckRequest, AvailabilityCheckResponse, TimeSlot


class AvailabilityService:
    def __init__(self, dao: AvailabilityDao | None = None):
        self.dao = dao or AvailabilityDao()

    def check_availability(self, request: AvailabilityCheckRequest) -> AvailabilityCheckResponse:
        """Check if a vehicle is available for the requested time window."""
        existing_slots = self.dao.get_slots_for_date(request.tour_date, request.vehicle_type)

        # Calculate requested time window
        start = datetime.strptime(request.pickup_time, "%H:%M")
        end = start + timedelta(hours=request.estimated_hours)
        end_time_str = end.strftime("%H:%M")

        # Check for conflicts
        conflicts = []
        for slot in existing_slots:
            if self._times_overlap(request.pickup_time, end_time_str, slot.start_time, slot.end_time):
                conflicts.append(slot)

        available = len(conflicts) == 0
        message = None
        if not available:
            message = f"Vehicle {request.vehicle_type} is booked during the requested time on {request.tour_date}"

        return AvailabilityCheckResponse(
            available=available,
            tourDate=request.tour_date,
            pickupTime=request.pickup_time,
            vehicleType=request.vehicle_type,
            conflictingSlots=conflicts,
            message=message,
        )

    def reserve_slot(self, date: str, vehicle_type: str, booking_id: str, pickup_time: str, estimated_hours: float) -> None:
        """Reserve a time slot for a booking."""
        start = datetime.strptime(pickup_time, "%H:%M")
        end = start + timedelta(hours=estimated_hours)

        slot = TimeSlot(
            bookingId=booking_id,
            startTime=pickup_time,
            endTime=end.strftime("%H:%M"),
            vehicleType=vehicle_type,
        )
        self.dao.reserve_slot(date, vehicle_type, slot)

    def release_slot(self, date: str, vehicle_type: str, booking_id: str) -> None:
        """Release a previously reserved slot (e.g., on cancellation)."""
        self.dao.release_slot(date, vehicle_type, booking_id)

    def _times_overlap(self, start1: str, end1: str, start2: str, end2: str) -> bool:
        """Check if two time ranges overlap."""
        s1 = self._time_to_minutes(start1)
        e1 = self._time_to_minutes(end1)
        s2 = self._time_to_minutes(start2)
        e2 = self._time_to_minutes(end2)
        return s1 < e2 and s2 < e1

    def _time_to_minutes(self, time_str: str) -> int:
        parts = time_str.split(":")
        return int(parts[0]) * 60 + int(parts[1])
