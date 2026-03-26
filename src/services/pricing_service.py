"""Dynamic pricing engine with Haversine distance calculation."""

from __future__ import annotations

from datetime import datetime, time

from dao.pricing_dao import PricingDao
from models.pricing import DestinationInput, PriceBreakdown, PriceCalculationRequest, PricingConfig
from utils.haversine import haversine_km
from utils.rounding import round_to_r5


# Peak hours: weekday 06:30-09:00, 16:00-18:30
PEAK_START_MORNING = time(6, 30)
PEAK_END_MORNING = time(9, 0)
PEAK_START_EVENING = time(16, 0)
PEAK_END_EVENING = time(18, 30)

# After hours: 20:00-05:00
AFTER_HOURS_START = time(20, 0)
AFTER_HOURS_END = time(5, 0)

# Average driving speed assumption for time estimation (km/h)
AVG_SPEED_KMH = 40.0


class PricingService:
    def __init__(self, dao: PricingDao | None = None):
        self.dao = dao or PricingDao()

    def get_config(self) -> PricingConfig:
        return self.dao.get_config()

    def update_config(self, config: PricingConfig) -> PricingConfig:
        return self.dao.put_config(config)

    def calculate_price(self, request: PriceCalculationRequest) -> PriceBreakdown:
        config = self.dao.get_config()

        # 1. Calculate route distance
        coords: list[tuple[float, float]] = [(request.pickup_latitude, request.pickup_longitude)]
        for dest in request.destinations:
            coords.append((dest.latitude, dest.longitude))
        if request.round_trip:
            coords.append((request.pickup_latitude, request.pickup_longitude))

        distance_km = self._calculate_route_distance(coords)

        # 2. Calculate dwell time
        total_dwell_minutes = sum(d.dwell_minutes for d in request.destinations)
        dwell_hours = total_dwell_minutes / 60.0

        # 3. Driving time estimate
        driving_hours = distance_km / AVG_SPEED_KMH if distance_km > 0 else 0.0
        estimated_hours = driving_hours + dwell_hours

        # 4. Base fare = flagfall + (distance × perKmRate) + (dwellHours × dwellPerHourRate)
        base_fare = config.flagfall + (distance_km * config.per_km_rate) + (dwell_hours * config.dwell_per_hour_rate)

        # 5. Vehicle multiplier
        vehicle_mult = self._get_vehicle_multiplier(request.vehicle_type, config)
        vehicle_surcharge = base_fare * (vehicle_mult - 1.0)
        subtotal = base_fare + vehicle_surcharge

        # 6. Peak surcharge
        peak_surcharge = 0.0
        if self._is_peak_time(request.tour_date, request.pickup_time):
            peak_surcharge = config.peak_surcharge

        # 7. After-hours surcharge
        after_hours_surcharge = 0.0
        if self._is_after_hours(request.pickup_time):
            after_hours_surcharge = config.after_hours_surcharge

        # 8. Airport fee
        airport_fee = 0.0
        if any(d.is_airport for d in request.destinations):
            airport_fee = config.airport_fee

        # 9. Child seat fees
        child_seat_fees = config.child_seat_fee * request.child_count

        # 10. Guide fee
        guide_fee = 0.0
        if request.guide_required:
            guide_fee = config.guide_fee_per_hour * estimated_hours

        # 11. Multi-stop discount (per stop beyond first)
        num_extra_stops = max(0, len(request.destinations) - 1)
        multi_stop_discount = config.multi_stop_discount * num_extra_stops

        # 12. Round-trip discount
        round_trip_discount = 0.0
        if request.round_trip:
            round_trip_discount = subtotal * (config.round_trip_discount_pct / 100.0)

        # 13. Total
        total = (
            subtotal
            + peak_surcharge
            + after_hours_surcharge
            + airport_fee
            + child_seat_fees
            + guide_fee
            - multi_stop_discount
            - round_trip_discount
        )

        # 14. Enforce minimum, round to R5
        total = max(total, config.minimum_price)
        total_rounded = round_to_r5(total)

        return PriceBreakdown(
            distanceKm=round(distance_km, 1),
            estimatedHours=round(estimated_hours, 1),
            baseFare=round_to_r5(base_fare),
            vehicleSurcharge=round_to_r5(vehicle_surcharge),
            peakSurcharge=round_to_r5(peak_surcharge),
            afterHoursSurcharge=round_to_r5(after_hours_surcharge),
            airportFee=round_to_r5(airport_fee),
            childSeatFees=round_to_r5(child_seat_fees),
            guideFee=round_to_r5(guide_fee),
            multiStopDiscount=round_to_r5(multi_stop_discount),
            roundTripDiscount=round_to_r5(round_trip_discount),
            totalPrice=total_rounded,
        )

    def _calculate_route_distance(self, coords: list[tuple[float, float]]) -> float:
        if len(coords) < 2:
            return 0.0
        total = 0.0
        for i in range(len(coords) - 1):
            total += haversine_km(coords[i][0], coords[i][1], coords[i + 1][0], coords[i + 1][1])
        return total

    def _get_vehicle_multiplier(self, vehicle_type: str, config: PricingConfig) -> float:
        vt = vehicle_type.lower()
        if vt == "sedan":
            return config.vehicle_multipliers.sedan
        elif vt == "minivan":
            return config.vehicle_multipliers.minivan
        elif vt == "minibus":
            return config.vehicle_multipliers.minibus
        return 1.0

    def _is_peak_time(self, tour_date: str, pickup_time: str) -> bool:
        try:
            dt = datetime.strptime(tour_date, "%Y-%m-%d")
            t = datetime.strptime(pickup_time, "%H:%M").time()
            # Weekends are peak (Saturday=5, Sunday=6)
            if dt.weekday() >= 5:
                return True
            # Weekday peak hours
            if PEAK_START_MORNING <= t <= PEAK_END_MORNING:
                return True
            if PEAK_START_EVENING <= t <= PEAK_END_EVENING:
                return True
        except ValueError:
            pass
        return False

    def _is_after_hours(self, pickup_time: str) -> bool:
        try:
            t = datetime.strptime(pickup_time, "%H:%M").time()
            if t >= AFTER_HOURS_START or t <= AFTER_HOURS_END:
                return True
        except ValueError:
            pass
        return False
