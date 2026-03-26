"""Integration test for complete booking flow."""

from unittest.mock import MagicMock, patch

import pytest
from moto import mock_aws

from dao.attraction_dao import AttractionDao
from dao.booking_dao import BookingDao
from models.attraction import Attraction
from models.booking import BookingStatus, CreateBookingRequest, Destination
from services.booking_service import BookingService


@pytest.fixture
def full_setup(dynamodb_table):
    """Set up all DAOs and services with real mocked DynamoDB."""
    attraction_dao = AttractionDao(table_name="ndeya-cape-explore-test")
    attraction_dao.table = dynamodb_table

    booking_dao = BookingDao(table_name="ndeya-cape-explore-test")
    booking_dao.table = dynamodb_table

    # Seed attractions
    attraction_dao.put(
        Attraction(
            attractionId="table-mountain",
            name="Table Mountain",
            description="Iconic flat-topped mountain",
            region="CITY_BOWL",
            category="NATURE",
            latitude=-33.9575,
            longitude=18.4034,
            address="Tafelberg Rd, Cape Town",
        )
    )
    attraction_dao.put(
        Attraction(
            attractionId="kirstenbosch",
            name="Kirstenbosch Gardens",
            description="Beautiful botanical gardens",
            region="SOUTHERN_SUBURBS",
            category="NATURE",
            latitude=-33.9881,
            longitude=18.4327,
            address="Rhodes Dr, Newlands",
        )
    )

    mock_publisher = MagicMock()

    booking_service = BookingService(
        dao=booking_dao,
        publisher=mock_publisher,
    )

    return {
        "booking_service": booking_service,
        "publisher": mock_publisher,
    }


class TestBookingFlow:
    @mock_aws
    def test_full_booking_lifecycle(self, full_setup):
        svc = full_setup["booking_service"]
        pub = full_setup["publisher"]

        # 1. Create booking (no pricing, no availability check)
        request = CreateBookingRequest(
            customerName="Test Customer",
            customerEmail="test@example.com",
            customerPhone="+27821234567",
            pickupAddress="V&A Waterfront, Cape Town",
            destinations=[
                Destination(
                    attractionId="table-mountain",
                    name="Table Mountain",
                    latitude=-33.9575,
                    longitude=18.4034,
                    dwellMinutes=120,
                ),
                Destination(
                    attractionId="kirstenbosch",
                    name="Kirstenbosch Gardens",
                    latitude=-33.9881,
                    longitude=18.4327,
                    dwellMinutes=90,
                ),
            ],
            tourDate="2026-04-15",
            pickupTime="08:00",
        )

        booking = svc.create_booking(request)
        assert booking.status == BookingStatus.PENDING
        assert booking.total_price == 0
        assert booking.distance_km == 0
        assert len(booking.destinations) == 2

        # BOOKING_CREATED event published
        pub.publish.assert_called_once_with("BOOKING_CREATED", booking.model_dump(by_alias=True))
        pub.reset_mock()

        # 2. Confirm
        confirmed = svc.update_status(booking.booking_id, "CONFIRMED")
        assert confirmed.status == BookingStatus.CONFIRMED

        # 3. Start
        started = svc.update_status(booking.booking_id, "IN_PROGRESS")
        assert started.status == BookingStatus.IN_PROGRESS

        # 4. Complete
        completed = svc.update_status(booking.booking_id, "COMPLETED")
        assert completed.status == BookingStatus.COMPLETED

    @mock_aws
    def test_multiple_bookings_same_time(self, full_setup):
        """Multiple bookings at the same time are now allowed (admin manages scheduling via WhatsApp)."""
        svc = full_setup["booking_service"]

        request = CreateBookingRequest(
            customerName="Test",
            customerEmail="test@example.com",
            customerPhone="+27821234567",
            pickupAddress="Cape Town",
            destinations=[
                Destination(
                    attractionId="table-mountain",
                    name="Table Mountain",
                    latitude=-33.9575,
                    longitude=18.4034,
                    dwellMinutes=120,
                ),
            ],
            tourDate="2026-04-15",
            pickupTime="09:00",
        )

        # Both bookings succeed — no availability check
        booking1 = svc.create_booking(request)
        assert booking1.status == BookingStatus.PENDING

        booking2 = svc.create_booking(request)
        assert booking2.status == BookingStatus.PENDING

    @mock_aws
    def test_cancel_booking(self, full_setup):
        svc = full_setup["booking_service"]

        request = CreateBookingRequest(
            customerName="Test",
            customerEmail="test@example.com",
            customerPhone="+27821234567",
            pickupAddress="Cape Town",
            destinations=[
                Destination(
                    attractionId="table-mountain",
                    name="Table Mountain",
                    latitude=-33.9575,
                    longitude=18.4034,
                    dwellMinutes=60,
                ),
            ],
            tourDate="2026-04-20",
            pickupTime="10:00",
        )

        booking = svc.create_booking(request)

        # Cancel
        cancelled = svc.cancel_booking(booking.booking_id, reason="Test cancel")
        assert cancelled.status == BookingStatus.CANCELLED
