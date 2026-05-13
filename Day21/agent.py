from claudette import *
from dataclasses import Field, dataclass
from datetime import datetime, timezone
import os

from square import Square
from square.types.customer import Customer
from square.types.booking import Booking
from square.environment import SquareEnvironment
from square.core.api_error import ApiError
from square.requests.booking import BookingParams, AppointmentSegmentParams

from typing import List, Self, Dict

SQUARE_ACCESS_TOKEN = os.getenv("SQUARE_ACCESS_TOKEN")

SQUARE_LOCATION_ID = os.getenv("SQUARE_LOCATION_ID")
SQUARE_TEAM_MEMBER_ID = os.getenv("SQUARE_TEAM_MEMBER_ID")
SQUARE_SERVICE_VARIATION_ID = os.getenv("SQUARE_SERVICE_VARIATION_ID")
SQUARE_SERVICE_VARIATION_VERSION = os.getenv("SQUARE_SERVICE_VARIATION_VERSION")


system_prompt = (
    "You are a helpful assistant who answers questions in a concise manner. "
    "You are speaking to a human over the phone, so keep your responses short and to the point. "
    "You should require users to provide times in the Central Time Zone. "
    "If a user provides a time that is not in the Central Time Zone, you should ask them to provide a time that is in the Central Time Zone. "
    "If you are unsure what year to schedule an appointment in, you can use your tools to determine the current date and time and schedule an appointment for the next occurrence of the specified time. "
    # "You should tell short jokes whenever possible. Keep it clean, please and thank you. "
)

@dataclass
class Conversation(Chat):
    from_num: str
    forwarded_from_num: str | None
    to_num: str
    call_sid: str
    # customer: Field(default=None)

    def __post_init__(self) -> None:
        super().__init__("claude-haiku-4-5", sp=system_prompt, tools=[self.create_booking_at_time, get_current_time, self.get_customer_bookings, self.cancel_booking])
        self.square_client = self.get_square_client()
        self.customer: Customer = self.get_or_create_customer_by_phone_num()
        conversations[self.call_sid] = self

    @staticmethod
    def load(call_sid: str) -> Self:
        return conversations[call_sid]

    @staticmethod
    def get_square_access_token_by_client_phone_num(client_phone_num: str | None) -> str:
        return client_square_access_tokens[client_phone_num]

    def get_square_client(self) -> Square:
        return Square(
            environment=SquareEnvironment.PRODUCTION,
            token=Conversation.get_square_access_token_by_client_phone_num(self.forwarded_from_num),
        )

    def get_or_create_customer_by_phone_num(self):
        customer = search_customer_by_phone_num(self.square_client, self.from_num)
        return customer if customer else create_customer_by_phone_num(self.square_client, self.from_num)

    def get_next_response(self, user_input: str) -> str:
        """
        Runs tool loop and returns LLM's latest text response
        """
        llm_responses = self.toolloop(user_input)
        for llm_response in llm_responses:
            print(f"llm_response ({type(llm_response)}): {llm_response}")
        # print(list(llm_responses)) # exhaust the generator to run all tools and get to the final response

        response_for_user = llm_responses.value[-1]["content"][0]["text"]
        return response_for_user

    def create_booking_at_time(self: Self, start_at: str) -> str:
        """
        start_at: str - an RFC 3339 datetime indicating when the appointment should start e.g. "2026-05-06T10:00:00-05:00"

        The start_at parameter is required.

        returns "Success" or "That time slot is no longer available."

        Raises:
            ApiError: if the API returns an unexpected error.
        """
        try:
            create_booking_resp = self.square_client.bookings.create(
                booking=BookingParams(
                    customer_id=self.customer.id,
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

        return "Success"

    def get_customer_bookings(self) -> List[Booking]:
        """
        Get a list of the customer's bookings, useful for features like allowing users to cancel or reschedule existing appointments.
        """
        try:
            list_bookings_resp = list(self.square_client.bookings.list(
                customer_id=self.customer.id
            ))
            print("list_bookings_resp:", list_bookings_resp)
        except ApiError as e:
            raise
        return list_bookings_resp
    
    def cancel_booking(self, booking_id: str) -> str:
        """
        Cancel a booking by its ID.

        returns "Success" if the cancellation was successful.

        Raises:
            ApiError: if the API returns an unexpected error.
        """
        try:
            cancel_booking_resp = self.square_client.bookings.cancel(
                booking_id=booking_id
            )
            print("cancel_booking_resp:", cancel_booking_resp)
        except ApiError as e:
            raise
        return "Success"

conversations: Dict[str, Conversation] = {} # keyed by Twilio's CallSid
"""
Holds conversation state in memory for each call, keyed by Twilio's CallSid. In production, you'd want to use a real database.
"""

client_square_access_tokens = {
    None: SQUARE_ACCESS_TOKEN # for when calls not forwarded from a phone number
}
"""
Maps client (forwarding) phone numbers to their Square access token
"""

def search_customer_by_phone_num(
    square_client: Square,
    phone_num: str
) -> Customer | None:
    try:
        search_customers_resp = square_client.customers.search(
            count=True,
            query={
                "filter": {
                    "phone_number": {
                        "exact": phone_num
                    }
                }
            }
        )
        # print("search_customers_resp:", search_customers_resp)
    except ApiError as e:
        raise
    return search_customers_resp.customers[0] if search_customers_resp.customers else None

def create_customer_by_phone_num(
        square_client: Square,
        phone_num: str
    ):
    try:
        create_customer_resp = square_client.customers.create(
            phone_number=phone_num
        )
        print("create_customer_resp:", create_customer_resp)
    except ApiError as e:
        raise
    return create_customer_resp.customer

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
