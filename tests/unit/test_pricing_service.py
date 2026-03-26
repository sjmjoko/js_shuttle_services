"""Tests for pricing service and calculation engine."""

import pytest
from moto import mock_aws

from dao.pricing_dao import PricingDao
from models.pricing import DestinationInput, PriceCalculationRequest, PricingConfig
from services.pricing_service import PricingService


@pytest.fixture
def pricing_dao(dynamodb_table):
    """Create a PricingDao with mocked table."""
    dao = PricingDao(table_name="ndeya-cape-explore-test")
    dao.table = dynamodb_table
    return dao


@pytest.fixture
def default_config():
    return PricingConfig()


@pytest.fixture
def pricing_service(pricing_dao, default_config):
    pricing_dao.put_config(default_config)
    return PricingService(dao=pricing_dao)


class TestPricingService:
    @mock_aws
    def test_calculate_basic_sedan_tour(self, pricing_service):
        request = PriceCalculationRequest(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9575, longitude=18.4034, dwellMinutes=60, isAirport=False),
            ],
            vehicleType="sedan",
            passengerCount=2,
            childCount=0,
            tourDate="2026-03-15",  # Saturday (peak)
            pickupTime="10:00",
            roundTrip=True,
            guideRequired=False,
        )
        breakdown = pricing_service.calculate_price(request)

        assert breakdown.total_price > 0
        assert breakdown.total_price % 5 == 0  # Rounded to R5
        assert breakdown.distance_km > 0
        assert breakdown.estimated_hours > 0
        assert breakdown.base_fare > 0

    @mock_aws
    def test_peak_surcharge_on_weekend(self, pricing_service):
        # Saturday = peak
        request = PriceCalculationRequest(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9575, longitude=18.4034, dwellMinutes=60, isAirport=False),
            ],
            vehicleType="sedan",
            passengerCount=2,
            childCount=0,
            tourDate="2026-03-14",  # Saturday
            pickupTime="10:00",
            roundTrip=False,
            guideRequired=False,
        )
        breakdown = pricing_service.calculate_price(request)
        assert breakdown.peak_surcharge > 0

    @mock_aws
    def test_after_hours_surcharge(self, pricing_service):
        request = PriceCalculationRequest(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9575, longitude=18.4034, dwellMinutes=60, isAirport=False),
            ],
            vehicleType="sedan",
            passengerCount=2,
            childCount=0,
            tourDate="2026-03-16",  # Monday
            pickupTime="21:00",  # After hours
            roundTrip=False,
            guideRequired=False,
        )
        breakdown = pricing_service.calculate_price(request)
        assert breakdown.after_hours_surcharge > 0

    @mock_aws
    def test_minibus_more_expensive_than_sedan(self, pricing_service):
        base_req = dict(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9575, longitude=18.4034, dwellMinutes=60, isAirport=False),
            ],
            passengerCount=2,
            childCount=0,
            tourDate="2026-03-16",
            pickupTime="10:00",
            roundTrip=False,
            guideRequired=False,
        )
        sedan = pricing_service.calculate_price(PriceCalculationRequest(vehicleType="sedan", **base_req))
        minibus = pricing_service.calculate_price(PriceCalculationRequest(vehicleType="minibus", **base_req))
        assert minibus.total_price >= sedan.total_price

    @mock_aws
    def test_airport_fee_added(self, pricing_service):
        request = PriceCalculationRequest(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9648, longitude=18.6017, dwellMinutes=30, isAirport=True),
            ],
            vehicleType="sedan",
            passengerCount=2,
            childCount=0,
            tourDate="2026-03-16",
            pickupTime="10:00",
            roundTrip=False,
            guideRequired=False,
        )
        breakdown = pricing_service.calculate_price(request)
        assert breakdown.airport_fee > 0

    @mock_aws
    def test_child_seat_fees(self, pricing_service):
        request = PriceCalculationRequest(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9575, longitude=18.4034, dwellMinutes=60, isAirport=False),
            ],
            vehicleType="sedan",
            passengerCount=2,
            childCount=2,
            tourDate="2026-03-16",
            pickupTime="10:00",
            roundTrip=False,
            guideRequired=False,
        )
        breakdown = pricing_service.calculate_price(request)
        assert breakdown.child_seat_fees > 0

    @mock_aws
    def test_guide_fee(self, pricing_service):
        request = PriceCalculationRequest(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9575, longitude=18.4034, dwellMinutes=60, isAirport=False),
            ],
            vehicleType="sedan",
            passengerCount=2,
            childCount=0,
            tourDate="2026-03-16",
            pickupTime="10:00",
            roundTrip=False,
            guideRequired=True,
        )
        breakdown = pricing_service.calculate_price(request)
        assert breakdown.guide_fee > 0

    @mock_aws
    def test_minimum_price_enforced(self, pricing_service):
        # Very short trip should still hit minimum
        request = PriceCalculationRequest(
            pickupLatitude=-33.9249,
            pickupLongitude=18.4241,
            destinations=[
                DestinationInput(latitude=-33.9250, longitude=18.4242, dwellMinutes=15, isAirport=False),
            ],
            vehicleType="sedan",
            passengerCount=1,
            childCount=0,
            tourDate="2026-03-16",
            pickupTime="10:00",
            roundTrip=False,
            guideRequired=False,
        )
        breakdown = pricing_service.calculate_price(request)
        assert breakdown.total_price >= 250
