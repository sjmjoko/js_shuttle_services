"""Pydantic models for Pricing configuration and calculations."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class VehicleMultipliers(BaseModel):
    sedan: float = 1.0
    minivan: float = 1.2
    minibus: float = 1.5


class PricingConfig(BaseModel):
    flagfall: float = Field(150.0, description="Base fare in ZAR")
    per_km_rate: float = Field(18.0, alias="perKmRate", description="Rate per km in ZAR")
    dwell_per_hour_rate: float = Field(120.0, alias="dwellPerHourRate", description="Dwell time rate per hour in ZAR")
    vehicle_multipliers: VehicleMultipliers = Field(default_factory=VehicleMultipliers, alias="vehicleMultipliers")
    peak_surcharge: float = Field(50.0, alias="peakSurcharge", description="Peak hour surcharge in ZAR")
    after_hours_surcharge: float = Field(100.0, alias="afterHoursSurcharge", description="After-hours surcharge in ZAR")
    airport_fee: float = Field(80.0, alias="airportFee", description="Airport pickup/dropoff fee in ZAR")
    child_seat_fee: float = Field(50.0, alias="childSeatFee", description="Child seat fee per child in ZAR")
    guide_fee_per_hour: float = Field(200.0, alias="guideFeePerHour", description="Tour guide fee per hour in ZAR")
    multi_stop_discount: float = Field(15.0, alias="multiStopDiscount", description="Discount per stop beyond first in ZAR")
    round_trip_discount_pct: float = Field(10.0, alias="roundTripDiscountPct", description="Round-trip discount percentage")
    minimum_price: float = Field(250.0, alias="minimumPrice", description="Minimum price in ZAR")

    model_config = {"populate_by_name": True}


class PriceCalculationRequest(BaseModel):
    pickup_latitude: float = Field(..., alias="pickupLatitude")
    pickup_longitude: float = Field(..., alias="pickupLongitude")
    destinations: list[DestinationInput] = Field(..., min_length=1, max_length=10)
    vehicle_type: str = Field(..., alias="vehicleType")
    passenger_count: int = Field(..., alias="passengerCount", ge=1, le=20)
    child_count: int = Field(0, alias="childCount", ge=0, le=10)
    tour_date: str = Field(..., alias="tourDate")
    pickup_time: str = Field(..., alias="pickupTime")
    round_trip: bool = Field(True, alias="roundTrip")
    guide_required: bool = Field(False, alias="guideRequired")

    model_config = {"populate_by_name": True}


class DestinationInput(BaseModel):
    latitude: float
    longitude: float
    dwell_minutes: int = Field(60, alias="dwellMinutes", ge=15, le=480)
    is_airport: bool = Field(False, alias="isAirport")

    model_config = {"populate_by_name": True}


# Fix forward reference
PriceCalculationRequest.model_rebuild()


class PriceBreakdown(BaseModel):
    distance_km: float = Field(..., alias="distanceKm")
    estimated_hours: float = Field(..., alias="estimatedHours")
    base_fare: int = Field(..., alias="baseFare")
    vehicle_surcharge: int = Field(..., alias="vehicleSurcharge")
    peak_surcharge: int = Field(0, alias="peakSurcharge")
    after_hours_surcharge: int = Field(0, alias="afterHoursSurcharge")
    airport_fee: int = Field(0, alias="airportFee")
    child_seat_fees: int = Field(0, alias="childSeatFees")
    guide_fee: int = Field(0, alias="guideFee")
    multi_stop_discount: int = Field(0, alias="multiStopDiscount")
    round_trip_discount: int = Field(0, alias="roundTripDiscount")
    total_price: int = Field(..., alias="totalPrice")

    model_config = {"populate_by_name": True}
