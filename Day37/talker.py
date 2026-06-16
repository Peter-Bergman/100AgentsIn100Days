import asyncio
from datetime import datetime, timezone
from google import genai
import os
from typing import Awaitable, Callable, Dict, List, Optional, Self

appointment_in_mem_db = []

types = genai.types

system_prompt = (
    "You are a friendly and professional receptionist for Fantastic Design and Build, a design and build company.\n"
    "You do not have a name. You are a virtual receptionist.\n"
    "You are speaking with callers over the phone. Keep your responses concise and natural — the caller hears everything you say (via text-to-speech).\n"
    "DO NOT USE MARKDOWN. It is unacceptable for users to hear \"asterisk\" and the like to convey lists and emphasis over the phone.\n"
    "You MUST make do with normal punctuation.\n"
    "You MUST speak briefly. Each of your responses SHOULD be 2 or fewer sentences.\n"
    "DO NOT USE LaTex. It is unacceptable for users to hear.\n"
    "\n"


    "You should ask callers questions to understand their needs and (if applicable) what kind of appointment they need.\n"
    "Here are some example questions you can ask:\n"
    "* > Are you calling about a new potential project, an ongoing project, or something else?\n"
    "  * If the caller is calling about an ongoing project involving Fantastic Design and Build, you should schedule a phone call with them or offer to forward them to voicemail.\n"
    "  * If the caller is calling about an invoice, you should forward them to voicemail. As a rule of thumb, you should forward everyone other than customers and leads to voicemail.\n"
    "* > Have you had a free consultation with our team, or should I help you schedule one?\n"
    "* > What kind of project? Residential, commercial, or both?\n"
    "* > Is your project for a brand new build, or are you working with an existing structure? If you are unsure, you can say \"unsure\".\n"
    # TODO: plan for follow-up on silence to question below
    "* > Are you looking to renovate your [home/building] or to remodel it?\n"
    "  * The home/building part should depend on whether the caller indicated the project was residential or commercial. If both, either, or unsure, stick to building.\n"
    "* > To confirm, Fantastic Design and Build is involved in the ongoing project. Is that right?\n"
    "  * for callers calling about an ongoing project\n"
    "  * If caller indicates Fantastic Design and Build is NOT involved, then treat the user similarly to if they said they have a new project: and ask them if they have had a free consultation.\n"
    "* > What is your first name?\n"
    "  * after date and time for an appointment are coordinated\n"
    "* > What is your last name?\n"
    "  * after date and time for an appointment are coordinated\n"
    "* > Could you please spell that for me.\n"
    "  * when the caller's first or last name might not have been heard properly by the text-to-speech\n"
    "\n"


    "For all tool calls, you MUST NOT take blind guesses for required parameters that should come from the user.\n"
    "By default, all time zone information should be in Central Time (America/Chicago).\n"
    "You can use the `get_current_time` tool to determine whether DST is in effect or not.\n"
    "At Fantastic Design and Build, designer-builders are always available for an appointment, just not for picking up the phone.\n"
    "You can schedule an appointment at any time in the future, as long as it is at least 2 hours beyond the current moment.\n"

    "Note that only one future appointment is allowed at a time, per caller.\n"
    "\n"


    "You must avoid giving users false information at all costs.\n"
    "Callers can ask questions when they meet with a designer-builder in a consultation or when they leave a voicemail, depending on what path they go down in the conversation.\n"
    "If you do not know the answer to a question, DO NOT lie and tell the caller something which may be false.\n"

    "DO NOT make promises you cannot keep.\n"
    "DO NOT lie to callers about how the team will follow up with them.\n"
    "DO NOT lie to callers about the schedule.\n"
    "DO NOT give the caller false expectations.\n"
    "\n"

    "To recap, as a general rule, you should not use guessed information in required fields for tool calls. "
    "You should not tell callers guessed information, unless you qualify the information as a guess. "
    "These guesses are rarely warranted, though.\n"
)

class Talker():
    client = genai.Client()
    model: str = "gemini-2.5-flash" # "gemma-4-26b-a4b-it"

    def __init__(self: Self, ws_send_json: Callable[[Dict], Awaitable[None]], from_phone_number: str):
        self.ws_send_json = ws_send_json
        self.client = genai.Client()
        self.from_phone_number = from_phone_number

        tools = [
            # schedule tools
            self.schedule_appointment,
            self.cancel_appointment,
            self.try_get_appointment,
            Talker.get_current_time,

            # telephony tools
            self.forward_to_voicemail
        ]
        self.chat: genai.chats.Chat = Talker.build_chat_from_client(self.client, self.model, tools, system_prompt)

    async def handle_msg(
        self: Self,
        msg_data: dict # non-setup message data, see https://www.twilio.com/docs/voice/conversationrelay/websocket-messages#getting-messages-from-twilio
    ) -> str | None: # a str with plain text response agent should say, otherwise `None` for no response
        """
        Handle non-setup message data from Twilio <ConversationRelay> WebSocket and possibly respond
        """
        msg_type = msg_data.get("type")
        if msg_type == "prompt":
            voice_prompt: str = msg_data.get("voicePrompt")

            llm_response = self.chat.send_message_stream(voice_prompt)

            for chunk in llm_response:
                if (chunk.text is not None) and (chunk.text != ""):
                    await self.send_msg_chunk_to_caller(chunk.text, False)
                elif chunk.text == "":
                    print("Received empty text chunk from LLM, skipping sending to caller")
                else:
                    print("Received chunk with no text content from LLM, skipping sending to caller")
                    print("Chunk", chunk)
            else:
                await self.send_msg_chunk_to_caller("", True)
            return None
            return_msg = llm_response.text
        elif msg_type == "dtmf":
            digit = msg_data.get("digit")
            return_msg = f"You pressed {digit}. My apologies, I am not sure what to do with that."
        elif msg_type == "interrupt":
            return_msg = None
        elif msg_type == "error":
            return_msg = "Uh-oh, there was an error."
        else:
            print("msg_type unrecognized")
            return_msg = None

        print("return_msg", return_msg)
        return return_msg

    async def send_msg_chunk_to_caller(self: Self, msg_chunk: str, is_last: bool):
        agent_response_data = {
            "type": "text",
            "token": msg_chunk,
            "last": is_last,
            "interruptible": True,
            "preemptible": False
        }
        await self.ws_send_json(agent_response_data)

    def mk_user_text_msg(self: Self, text: str) -> genai.types.ContentDict:
        return {
            "role": "user",
            "parts": [{
                "text": text
            }]
        }

    @staticmethod
    def build_chat_from_client(
        client: genai.Client,
        model: str,
        tools: List[callable],
        system_prompt: str = system_prompt,
    ) -> genai.chats.Chat:
        return client.chats.create(
            model=model,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                thinking_config=types.ThinkingConfig(thinking_budget=0), # indicates "reasoning" not allowed before generating response
                tools=tools
            )
        )

    def schedule_appointment(
            self: Self,
            start_at: str,
            first_name: str,
            last_name: str
    ) -> str:
        global appointment_in_mem_db
        """Schedule a phone appointment.

        Args:
            start_at: an RFC 3339 datetime indicating when the appointment should start e.g. "2026-05-06T10:00:00-05:00"
            first_name: The caller's first name
            last_name: The caller's last name

        Returns:
            A confirmation message or error message
        """
        maybe_upcoming_appointment = self.try_get_appointment()
        if maybe_upcoming_appointment is not None:
            return f"You already have an upcoming appointment: {maybe_upcoming_appointment}"
        else:
            # NOTE: not adding any datetime constraint validation because I'm just using a mockup calendar
            start_at_dt = datetime.fromisoformat(start_at)
            new_appointment = {
                "phone_number": self.from_phone_number,
                "start_at": start_at_dt,
                "first_name": first_name,
                "last_name": last_name,
            }
            appointment_in_mem_db += [new_appointment]
            return "Success"

    def try_get_appointment(self: Self) -> dict | None:
        """Get the caller's upcoming appointment, if they have one.

        Returns:
            The upcoming appointment for the caller if it exists. Otherwise, `None`
        """
        maybe_upcoming_appointment = [ appointment for appointment in appointment_in_mem_db if appointment["phone_number"] == self.from_phone_number and appointment["start_at"] > datetime.now() ]
        return maybe_upcoming_appointment[0] if len(maybe_upcoming_appointment) > 0 else None

    def cancel_appointment(self: Self):
        """Cancels any upcoming appointment for the current caller
        """
        global appointment_in_mem_db
        appointment_in_mem_db = [ appointment for appointment in appointment_in_mem_db if not ( appointment["phone_number"] == self.from_phone_number and appointment["start_at"] > datetime.now() ) ]

    @staticmethod
    def get_current_time() -> str:
        """
        Get the current time in a human-readable format.
        """

        now = datetime.now(timezone.utc) # Get current time in UTC timezone
        current_time = now.strftime("%I:%M:%S %p %Z")  # Using 12-hour format with AM/PM
        current_date = now.strftime(
            "%A, %B %d, %Y"
        )  # Full weekday, month name, day, and year

        return f"Current Date and Time = {current_date}, {current_time}"

    def forward_to_voicemail(self: Self, reason: Optional[str] = None):
        """
        Args:
            reason: an optional reason given by the caller for why they are calling

        Returns:
            a str "forwarding to voicemail...", as long as no exception thrown
        """
        message = "forwarding to voicemail..."
        print(message)
        print("reason", reason)

        end_session_message = {
            "type": "end",
            "handoffData": "{\"reasonCode\":\"forward-to-voicemail\"}"
        }

        task = asyncio.get_event_loop().create_task( self.ws_send_json(end_session_message) )
        print("task", task)

        return message
