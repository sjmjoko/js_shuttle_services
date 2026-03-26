"""Tests for AvailabilityService."""

import pytest
from moto import mock_aws

from dao.availability_dao import AvailabilityDao
from models.availability import AvailabilityCheckRequest
from services.availability_service import AvailabilityService


@pytest.fixture
def availability_dao(dynamodb_table):
    dao = AvailabilityDao(table_name="ndeya-cape-explore-test")
    dao.table = dynamodb_table
    return dao


@pytest.fixture
def availability_service(availability_dao):
    return AvailabilityService(dao=availability_dao)


class TestAvailabilityService:
    @mock_aws
    def test_empty_date_is_available(self, availability_service):
        request = AvailabilityCheckRequest(
            tourDate="2026-04-01",
            pickupTime="09:00",
            estimatedHours=4.0,
            vehicleType="sedan",
        )
        result = availability_service.check_availability(request)
        assert result.available is True
        assert len(result.conflicting_slots) == 0

    @mock_aws
    def test_reserve_then_conflict(self, availability_service):
        # Reserve a slot
        availability_service.reserve_slot(
            date="2026-04-01",
            vehicle_type="sedan",
            booking_id="bk-001",
            pickup_time="09:00",
            estimated_hours=4.0,
        )

        # Check overlapping time
        request = AvailabilityCheckRequest(
            tourDate="2026-04-01",
            pickupTime="10:00",
            estimatedHours=3.0,
            vehicleType="sedan",
        )
        result = availability_service.check_availability(request)
        assert result.available is False
        assert len(result.conflicting_slots) == 1

    @mock_aws
    def test_different_vehicle_no_conflict(self, availability_service):
        availability_service.reserve_slot(
            date="2026-04-01",
            vehicle_type="sedan",
            booking_id="bk-001",
            pickup_time="09:00",
            estimated_hours=4.0,
        )

        # Different vehicle type
        request = AvailabilityCheckRequest(
            tourDate="2026-04-01",
            pickupTime="09:00",
            estimatedHours=4.0,
            vehicleType="minivan",
        )
        result = availability_service.check_availability(request)
        assert result.available is True

    @mock_aws
    def test_release_makes_available_again(self, availability_service):
        availability_service.reserve_slot(
            date="2026-04-01",
            vehicle_type="sedan",
            booking_id="bk-001",
            pickup_time="09:00",
            estimated_hours=4.0,
        )

        # Release slot
        availability_service.release_slot("2026-04-01", "sedan", "bk-001")

        # Should be available again
        request = AvailabilityCheckRequest(
            tourDate="2026-04-01",
            pickupTime="09:00",
            estimatedHours=4.0,
            vehicleType="sedan",
        )
        result = availability_service.check_availability(request)
        assert result.available is True

    @mock_aws
    def test_non_overlapping_times_no_conflict(self, availability_service):
        availability_service.reserve_slot(
            date="2026-04-01",
            vehicle_type="sedan",
            booking_id="bk-001",
            pickup_time="09:00",
            estimated_hours=2.0,
        )

        # Later time slot
        request = AvailabilityCheckRequest(
            tourDate="2026-04-01",
            pickupTime="14:00",
            estimatedHours=3.0,
            vehicleType="sedan",
        )
        result = availability_service.check_availability(request)
        assert result.available is True
