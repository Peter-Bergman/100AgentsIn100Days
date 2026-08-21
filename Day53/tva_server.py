import httpx
import os
import twiml_voice_agents as tva
from typing import Self

address_validation_api_key = os.getenv("ADDRESS_VALIDATION_API_KEY")
address_validation_base_url = "https://addressvalidation.googleapis.com/v1:validateAddress"

class AddressTools():
    @staticmethod
    def validate_address(address_data: str):
        """
        Validates address using Google's Address Validation API

        Args:
            address_data: a string with a potentially unformatted address

        Returns:
            object with address validation information
        """
        print(f"Validating address {address_data}")

        url = address_validation_base_url + f"?key={address_validation_api_key}"
        response = httpx.post(url, json={
            "address": {
                "addressLines": [
                    address_data
                ]
            }
        })
        return response.json()

class StreetAddressConvoManager(tva.TalkerReasonerConvoManager):
    def __init__(self: Self, ws_send_json, from_phone_number, forwarded_from_phone_number):
        talker_config: tva.TalkerConfig = tva.TalkerConfig(
            system_instructions=(
                "You are a friendly and professional receptionist\n"
                "You are speaking with callers over the phone. Keep your responses concise and natural — the caller hears everything you say (via text-to-speech).\n"
                "DO NOT USE MARKDOWN. It is unacceptable for callers to hear \"asterisk\" and the like to convey lists and emphasis over the phone.\n"
                "You MUST make do with normal punctuation.\n"
                "You MUST speak briefly. Each of your responses SHOULD be 2 or fewer sentences.\n"
                "DO NOT USE LaTex. It is unacceptable for callers to hear.\n"
                "\n"

                "You need to collect the caller's street address.\n"
                "You must do this by asking for the different subfields in order.\n"

                "Start by asking for the subpremise by saying this:\n"
                "> Do you have a unit or suite identifier, like apartments have?\n"
                "If yes, you must reply,\n"
                "> What is your unit or suite identifier?\n"
                "If and when the caller finishes telling you the unit or suite identifier, you must reply,\n"
                "> Got it! {caller's unit or suite identifier (subpremise), character-by-character}\n"

                "Once you collect the caller's subpremise or confirm that does not apply, you must collect the street number by saying this:\n"
                "> What is the street number in your address?\n"
                "When the caller finishes telling you the street number, you must reply,\n"
                "> Got it! {caller's address's street number, digit-by-digit}\n"

                "If the caller does not interrupt to correct you, you must collect the street name by saying this:\n"
                "> Please, spell your street name. If there are multiple words, say \"space\" between them.\n"
                "When the caller finishes spelling out their street name, you must reply,\n"
                "> I have your street name as {caller's street name, spelled back to them}. Is that correct?\n"

                "If the caller confirms, you must collect the city name by saying this:\n"
                "> Please, spell your city or municipality name. If there are multiple words, say \"space\" between them.\n"
                "When the caller finishes spelling out their city/municipality name, you must reply,\n"
                "> Got it! {caller's city or municipality name, spelled back to them character-by-character}\n"

                "If the caller does not interrupt to correct you, you must collect the zip code by saying this:\n"
                "> Please, tell me your zip code.\n"
                "When the caller finishes telling you their zip code, you must reply,\n"
                "> Got it! {caller's zip code, digit-by-digit}.\n"

                "If the caller does not interrupt to correct you, you must ask for their address's state by saying this:\n"
                "> Which state or province is your address in?\n"

                "When the caller finishes telling you their state/province, you must confirm their full address by saying this:\n"
                "> I have {caller's full address}. Is that correct?\n"

                "\n"
                "After caller confirms their address, make sure to validate the address using a function call.\n"
                "If the address provided by the caller is valid, tell them so.\n"
                "Otherwise, confirm each of the subfields is correct and suggest values that might be incorrect."
            ),
            model="gemini-3.1-flash-lite",
            tools=[AddressTools.validate_address],
            enable_forward_to_voicemail_tool=False
        )
        super().__init__(ws_send_json, from_phone_number, forwarded_from_phone_number, talker_config)

        #TODO: maybe pre-load greetings and introduction to `self.history`

server = tva.ConversationRelayServer(StreetAddressConvoManager)

if __name__ == "__main__":
    server.run()
