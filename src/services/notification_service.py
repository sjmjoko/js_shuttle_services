"""SES email notification service."""

from __future__ import annotations

import os

import boto3
from aws_lambda_powertools import Logger

logger = Logger()

SENDER_EMAIL = os.environ.get("SES_SENDER_EMAIL", "bookings@ndeya.co.za")


class NotificationService:
    def __init__(self, sender_email: str | None = None):
        self.ses = boto3.client("ses", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
        self.sender = sender_email or SENDER_EMAIL

    def _build_details_table(self, booking: dict) -> str:
        """Build an HTML table with all booking details."""
        destinations = booking.get("destinations", [])
        dest_names = ", ".join(d.get("name", "") for d in destinations)
        passenger_count = booking.get("passengerCount", 1)
        child_count = booking.get("childCount", 0)
        passengers = str(passenger_count)
        if child_count > 0:
            passengers += f" ({child_count} child{'ren' if child_count > 1 else ''})"
        vehicle_type = (booking.get("vehicleType") or "TBD").replace("-", " ").title()

        rows = [
            ("Booking ID", booking.get("bookingId", "")),
            ("Tour Date", booking.get("tourDate", "TBD")),
            ("Pickup Time", booking.get("pickupTime", "TBD")),
            ("Vehicle", vehicle_type),
            ("Passengers", passengers),
            ("Destinations", dest_names),
            ("Pickup Address", booking.get("pickupAddress", "")),
            ("Round Trip", "Yes" if booking.get("roundTrip") else "No"),
            ("Tour Guide", "Yes" if booking.get("guideRequired") else "No"),
            ("Special Requests", booking.get("specialRequests") or "None"),
        ]

        row_html = ""
        for label, value in rows:
            row_html += (
                f'<tr><td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>{label}</strong></td>'
                f'<td style="padding: 8px; border-bottom: 1px solid #ddd;">{value}</td></tr>\n'
            )
        return f'<table style="border-collapse: collapse; width: 100%;">{row_html}</table>'

    def send_booking_confirmation(self, booking: dict) -> None:
        subject = f"Booking Received — {booking.get('bookingId', '')[:8]}"
        customer_name = booking.get("customerName", "Guest")
        details_table = self._build_details_table(booking)

        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #0A6FB3;">JC Shuttle Services</h2>
            <h3>Booking Received</h3>
            <p>Hello {customer_name},</p>
            <p>Your tour booking has been received. Our team will contact you via WhatsApp to discuss pricing and confirm your booking.</p>
            {details_table}
            <p style="margin-top: 20px;">We will be in touch shortly via WhatsApp. If you have questions, reply to this email.</p>
            <p>Enkosi, JC Shuttle Services</p>
        </body>
        </html>
        """

        self._send_email(
            to=booking.get("customerEmail", ""),
            subject=subject,
            html_body=html_body,
        )

    def send_status_update(self, detail: dict) -> None:
        booking_id = detail.get("bookingId", "")
        new_status = detail.get("newStatus", "")
        customer_name = detail.get("customerName", "Guest")
        customer_email = detail.get("customerEmail", "")

        status_messages = {
            "CONFIRMED": "Your tour has been confirmed! Our driver will be there on time.",
            "IN_PROGRESS": "Your tour is now in progress. Enjoy Cape Town!",
            "COMPLETED": "Your tour is complete. We hope you had an amazing time!",
            "CANCELLED": "Your booking has been cancelled.",
        }

        message = status_messages.get(new_status, f"Your booking status has been updated to {new_status}.")

        subject = f"Booking Update — {new_status}"
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #0A6FB3;">JC Shuttle Services</h2>
            <h3>Booking Status Update</h3>
            <p>Hello {customer_name},</p>
            <p>{message}</p>
            <p><strong>Booking ID:</strong> {booking_id}</p>
            <p><strong>New Status:</strong> {new_status}</p>
            <p>Enkosi, JC Shuttle Services</p>
        </body>
        </html>
        """

        self._send_email(to=customer_email, subject=subject, html_body=html_body)

    def send_owner_booking_alert(self, booking: dict) -> None:
        customer_name = booking.get("customerName", "Guest")
        tour_date = booking.get("tourDate", "TBD")
        details_table = self._build_details_table(booking)

        subject = f"New Booking — {customer_name} — {tour_date}"

        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2 style="color: #0A6FB3;">JC Shuttle Services</h2>
            <h3>New Booking Alert</h3>
            <table style="border-collapse: collapse; width: 100%; margin-bottom: 16px;">
                <tr><td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>Customer Name</strong></td>
                    <td style="padding: 8px; border-bottom: 1px solid #ddd;">{customer_name}</td></tr>
                <tr><td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>Email</strong></td>
                    <td style="padding: 8px; border-bottom: 1px solid #ddd;">{booking.get('customerEmail', '')}</td></tr>
                <tr><td style="padding: 8px; border-bottom: 1px solid #ddd;"><strong>Phone</strong></td>
                    <td style="padding: 8px; border-bottom: 1px solid #ddd;">{booking.get('customerPhone', '')}</td></tr>
            </table>
            {details_table}
            <p style="margin-top: 10px;"><em>Price to be negotiated via WhatsApp with the customer.</em></p>
            <p>Enkosi, JC Shuttle Services</p>
        </body>
        </html>
        """

        self._send_email(to=self.sender, subject=subject, html_body=html_body)

    def _send_email(self, to: str, subject: str, html_body: str) -> None:
        if not to:
            logger.warning("No recipient email, skipping send")
            return
        try:
            self.ses.send_email(
                Source=self.sender,
                Destination={"ToAddresses": [to]},
                Message={
                    "Subject": {"Data": subject, "Charset": "UTF-8"},
                    "Body": {
                        "Html": {"Data": html_body, "Charset": "UTF-8"},
                    },
                },
            )
            logger.info("Email sent", extra={"to": to, "subject": subject})
        except Exception:
            logger.exception("Failed to send email", extra={"to": to})
