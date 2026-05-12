"""
requirements: squareup
"""

import os
from datetime import datetime, timezone
from pydantic import BaseModel, Field

import os

from square import Square
from square.environment import SquareEnvironment
from square.core.api_error import ApiError
from square.requests.booking import BookingParams, AppointmentSegmentParams

SQUARE_ACCESS_TOKEN = os.getenv("SQUARE_ACCESS_TOKEN")
SQUARE_CUSTOMER_ID = os.getenv("SQUARE_CUSTOMER_ID")
SQUARE_LOCATION_ID = os.getenv("SQUARE_LOCATION_ID")
SQUARE_TEAM_MEMBER_ID = os.getenv("SQUARE_TEAM_MEMBER_ID")
SQUARE_SERVICE_VARIATION_ID = os.getenv("SQUARE_SERVICE_VARIATION_ID")
SQUARE_SERVICE_VARIATION_VERSION = os.getenv("SQUARE_SERVICE_VARIATION_VERSION")


def create_booking_at_time(start_at: str) -> str:
    """
    start_at: str - an RFC 3339 datetime indicating when the appointment should start e.g. "2026-05-06T10:00:00-05:00"

    The start_at parameter is required.

    returns "Success" or "That time slot is no longer available."

    Raises:
        ApiError: if the API returns an unexpected error.
    """
    try:
        square_client = Square(
            environment=SquareEnvironment.PRODUCTION,
            token=SQUARE_ACCESS_TOKEN,
        )

        create_booking_resp = square_client.bookings.create(
            booking=BookingParams(
                customer_id=SQUARE_CUSTOMER_ID,
                start_at=start_at,
                location_id=SQUARE_LOCATION_ID,
                appointment_segments=[
                    AppointmentSegmentParams(
                        team_member_id=SQUARE_TEAM_MEMBER_ID,
                        service_variation_id=SQUARE_SERVICE_VARIATION_ID,
                        service_variation_version=SQUARE_SERVICE_VARIATION_VERSION,
                    )
                ],
            )
        )
    except ApiError as e:
        time_slot_not_avail_errs = [
            err
            for err in e.errors
            if err.category == "INVALID_REQUEST_ERROR"
            and err.field == "start_at"
            and err.detail == "That time slot is no longer available."
        ]
        if len(time_slot_not_avail_errs) > 0:
            return "That time slot is no longer available."
        else:
            raise

    # print(create_booking_resp)
    return "Success"

def get_current_time() -> str:
    """
    Get the current time in a more human-readable format.
    """

    now = datetime.now(timezone.utc) # Get current time in local timezone
    current_time = now.strftime("%I:%M:%S %p %Z")  # Using 12-hour format with AM/PM
    current_date = now.strftime(
        "%A, %B %d, %Y"
    )  # Full weekday, month name, day, and year

    return f"Current Date and Time = {current_date}, {current_time}"
