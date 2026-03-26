"""Custom exceptions for Ndeya Cape Explore."""

from __future__ import annotations


class NdeyaError(Exception):
    """Base exception for all Ndeya Cape Explore errors."""

    def __init__(self, message: str, code: str = "INTERNAL_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)


class BookingNotFoundError(NdeyaError):
    def __init__(self, booking_id: str):
        self.booking_id = booking_id
        super().__init__(
            message=f"Booking '{booking_id}' not found",
            code="BOOKING_NOT_FOUND",
            status_code=404,
        )


class AttractionNotFoundError(NdeyaError):
    def __init__(self, attraction_id: str):
        self.attraction_id = attraction_id
        super().__init__(
            message=f"Attraction '{attraction_id}' not found",
            code="ATTRACTION_NOT_FOUND",
            status_code=404,
        )


class ConflictError(NdeyaError):
    def __init__(self, message: str):
        super().__init__(message=message, code="CONFLICT", status_code=409)


class ValidationError(NdeyaError):
    def __init__(self, message: str, details: dict | list | None = None):
        self.details = details
        super().__init__(message=message, code="VALIDATION_ERROR", status_code=400)


class InvalidStatusTransitionError(NdeyaError):
    def __init__(self, current_status: str, target_status: str, allowed: list[str]):
        self.current_status = current_status
        self.target_status = target_status
        self.allowed = allowed
        super().__init__(
            message=f"Cannot transition from '{current_status}' to '{target_status}'. "
            f"Allowed: {', '.join(allowed) if allowed else 'none'}",
            code="INVALID_STATUS_TRANSITION",
            status_code=422,
        )


class AvailabilityConflictError(NdeyaError):
    def __init__(self, date: str, vehicle_type: str):
        super().__init__(
            message=f"No availability for {vehicle_type} on {date}",
            code="AVAILABILITY_CONFLICT",
            status_code=409,
        )


class PricingConfigNotFoundError(NdeyaError):
    def __init__(self):
        super().__init__(
            message="Pricing configuration not found",
            code="PRICING_CONFIG_NOT_FOUND",
            status_code=404,
        )
