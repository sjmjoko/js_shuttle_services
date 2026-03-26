"""WhatsApp Cloud API service for admin notifications."""

from __future__ import annotations

import json
import os
import urllib.request
import urllib.error

from aws_lambda_powertools import Logger

logger = Logger()

WHATSAPP_API_URL = "https://graph.facebook.com/v21.0"


class WhatsAppService:
    def __init__(
        self,
        phone_number_id: str | None = None,
        access_token: str | None = None,
        admin_number: str | None = None,
    ):
        self.phone_number_id = phone_number_id or os.environ.get("WHATSAPP_PHONE_NUMBER_ID", "")
        self.access_token = access_token or os.environ.get("WHATSAPP_ACCESS_TOKEN", "")
        self.admin_number = admin_number or os.environ.get("ADMIN_WHATSAPP_NUMBER", "")

    def send_booking_alert(self, booking: dict) -> None:
        """Send a WhatsApp message to admin with booking details. Fire-and-forget."""
        if not self.phone_number_id or not self.access_token or not self.admin_number:
            logger.warning("WhatsApp not configured, skipping alert")
            return

        message = self._format_booking_message(booking)
        try:
            self._send_text_message(self.admin_number, message)
            logger.info("WhatsApp alert sent to admin", extra={"bookingId": booking.get("bookingId", "")})
        except Exception:
            logger.exception("Failed to send WhatsApp alert")

    def _format_booking_message(self, booking: dict) -> str:
        destinations = booking.get("destinations", [])
        dest_lines = "\n".join(
            f"  {i + 1}. {d.get('name', 'Unknown')}" for i, d in enumerate(destinations)
        )

        special = booking.get("specialRequests") or "None"

        return (
            f"\U0001f195 New Booking Request\n"
            f"\n"
            f"\U0001f464 Customer: {booking.get('customerName', 'Unknown')}\n"
            f"\U0001f4e7 Email: {booking.get('customerEmail', '')}\n"
            f"\U0001f4f1 Phone: {booking.get('customerPhone', '')}\n"
            f"\n"
            f"\U0001f4cd Pickup: {booking.get('pickupAddress', '')}\n"
            f"\U0001f4c5 Date: {booking.get('tourDate', 'TBD')} at {booking.get('pickupTime', 'TBD')}\n"
            f"\n"
            f"\U0001f5fa\ufe0f Destinations:\n"
            f"{dest_lines}\n"
            f"\n"
            f"\U0001f4dd Special Requests: {special}\n"
            f"\n"
            f"Booking ID: {booking.get('bookingId', '')}"
        )

    def _send_text_message(self, to: str, body: str) -> None:
        url = f"{WHATSAPP_API_URL}/{self.phone_number_id}/messages"
        payload = json.dumps({
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {"body": body},
        }).encode("utf-8")

        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        with urllib.request.urlopen(req, timeout=10) as resp:
            logger.debug("WhatsApp API response", extra={"status": resp.status})
