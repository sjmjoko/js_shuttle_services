"""Tests for BookingService."""

from unittest.mock import MagicMock, patch

import pytest
from moto import mock_aws

from dao.booking_dao import BookingDao
from exceptions.errors import InvalidStatusTransitionError
from models.booking import BookingStatus, CreateBookingRequest, Destination
from services.booking_service import BookingService


@pytest.fixture
def booking_dao(dynamodb_table):
    dao = BookingDao(table_name="ndeya-cape-explore-test")
    dao.table = dynamodb_table
    return dao


@pytest.fixture
def mock_publisher():
    return MagicMock()


@pytest.fixture
def booking_service(booking_dao, mock_publisher):
    return BookingService(
        dao=booking_dao,
        publisher=mock_publisher,
    )


@pytest.fixture
def create_request():
    return CreateBookingRequest(
        customerName="John Doe",
        customerEmail="john@example.com",
        customerPhone="+27821234567",
        pickupAddress="100 Long St, Cape Town",
        destinations=[
            Destination(
                attractionId="table-mountain",
                name="Table Mountain",
                latitude=-33.9575,
                longitude=18.4034,
                dwellMinutes=120,
            )
        ],
        tourDate="2026-04-01",
        pickupTime="09:00",
    )


class TestBookingService:
    @mock_aws
    def test_create_booking_success(self, booking_service, create_request, mock_publisher):
        booking = booking_service.create_booking(create_request)

        assert booking.booking_id is not None
        assert booking.status == BookingStatus.PENDING
        assert booking.total_price == 0
        assert booking.distance_km == 0
        assert booking.estimated_hours == 0
        assert booking.customer_name == "John Doe"

        # Event published
        mock_publisher.publish.assert_called_once()
        call_args = mock_publisher.publish.call_args
        assert call_args[0][0] == "BOOKING_CREATED"

    @mock_aws
    def test_create_booking_with_optional_fields(self, booking_service, mock_publisher):
        request = CreateBookingRequest(
            customerName="Jane Doe",
            customerEmail="jane@example.com",
            customerPhone="+27829876543",
            pickupAddress="V&A Waterfront, Cape Town",
            pickupLatitude=-33.9036,
            pickupLongitude=18.4207,
            destinations=[
                Destination(
                    attractionId="kirstenbosch",
                    name="Kirstenbosch Gardens",
                    latitude=-33.9881,
                    longitude=18.4327,
                    dwellMinutes=90,
                )
            ],
            vehicleType="minivan",
            passengerCount=4,
            childCount=1,
            tourDate="2026-05-10",
            pickupTime="10:00",
            roundTrip=True,
            guideRequired=True,
            specialRequests="Need child seat",
        )
        booking = booking_service.create_booking(request)

        assert booking.vehicle_type == "minivan"
        assert booking.passenger_count == 4
        assert booking.child_count == 1
        assert booking.round_trip is True
        assert booking.guide_required is True
        assert booking.special_requests == "Need child seat"
        assert booking.total_price == 0

    @mock_aws
    def test_update_status_valid_transition(self, booking_service, create_request, mock_publisher):
        booking = booking_service.create_booking(create_request)
        mock_publisher.reset_mock()

        updated = booking_service.update_status(booking.booking_id, "CONFIRMED")
        assert updated.status == BookingStatus.CONFIRMED
        mock_publisher.publish.assert_called_once()

    @mock_aws
    def test_update_status_invalid_transition(self, booking_service, create_request):
        booking = booking_service.create_booking(create_request)

        with pytest.raises(InvalidStatusTransitionError):
            booking_service.update_status(booking.booking_id, "COMPLETED")

    @mock_aws
    def test_cancel_booking(self, booking_service, create_request, mock_publisher):
        booking = booking_service.create_booking(create_request)
        mock_publisher.reset_mock()

        cancelled = booking_service.cancel_booking(booking.booking_id, reason="Change of plans")
        assert cancelled.status == BookingStatus.CANCELLED
        mock_publisher.publish.assert_called_once()
