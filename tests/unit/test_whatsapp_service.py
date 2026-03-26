"""Tests for WhatsAppService."""

from unittest.mock import MagicMock, patch, Mock
import json

import pytest

from services.whatsapp_service import WhatsAppService


@pytest.fixture
def whatsapp_service():
    return WhatsAppService(
        phone_number_id="123456789",
        access_token="test-token",
        admin_number="27821234567",
    )


@pytest.fixture
def sample_booking():
    return {
        "bookingId": "abc-123-def",
        "customerName": "John Doe",
        "customerEmail": "john@example.com",
        "customerPhone": "+27821234567",
        "pickupAddress": "100 Long St, Cape Town",
        "tourDate": "2026-04-01",
        "pickupTime": "09:00",
        "destinations": [
            {"name": "Table Mountain"},
            {"name": "Kirstenbosch Gardens"},
        ],
        "specialRequests": "Wheelchair accessible vehicle",
    }


class TestWhatsAppService:
    def test_format_booking_message(self, whatsapp_service, sample_booking):
        message = whatsapp_service._format_booking_message(sample_booking)

        assert "New Booking Request" in message
        assert "John Doe" in message
        assert "john@example.com" in message
        assert "+27821234567" in message
        assert "100 Long St, Cape Town" in message
        assert "2026-04-01" in message
        assert "09:00" in message
        assert "Table Mountain" in message
        assert "Kirstenbosch Gardens" in message
        assert "Wheelchair accessible vehicle" in message
        assert "abc-123-def" in message

    def test_format_booking_message_no_special_requests(self, whatsapp_service):
        booking = {
            "bookingId": "xyz-789",
            "customerName": "Jane",
            "customerEmail": "jane@example.com",
            "customerPhone": "+27829876543",
            "pickupAddress": "V&A Waterfront",
            "tourDate": "2026-05-10",
            "pickupTime": "10:00",
            "destinations": [{"name": "Cape Point"}],
        }
        message = whatsapp_service._format_booking_message(booking)

        assert "Special Requests: None" in message

    @patch("services.whatsapp_service.urllib.request.urlopen")
    def test_send_booking_alert_success(self, mock_urlopen, whatsapp_service, sample_booking):
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)
        mock_urlopen.return_value = mock_response

        whatsapp_service.send_booking_alert(sample_booking)

        mock_urlopen.assert_called_once()
        call_args = mock_urlopen.call_args
        request_obj = call_args[0][0]
        assert "123456789" in request_obj.full_url
        assert request_obj.get_header("Authorization") == "Bearer test-token"

        body = json.loads(request_obj.data)
        assert body["messaging_product"] == "whatsapp"
        assert body["to"] == "27821234567"
        assert body["type"] == "text"
        assert "John Doe" in body["text"]["body"]

    @patch("services.whatsapp_service.urllib.request.urlopen")
    def test_send_booking_alert_api_failure_does_not_raise(self, mock_urlopen, whatsapp_service, sample_booking):
        mock_urlopen.side_effect = Exception("API down")

        # Should not raise — fire-and-forget
        whatsapp_service.send_booking_alert(sample_booking)

    def test_send_booking_alert_not_configured(self):
        service = WhatsAppService(phone_number_id="", access_token="", admin_number="")

        # Should not raise, should just skip
        service.send_booking_alert({"bookingId": "test"})
