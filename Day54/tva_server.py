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

with open("./sys_instr_preamble.md", "rt") as f: system_instructions_preamble = f.read()
with open("./collecting_address.md", "rt") as f: collecting_address_instructions = f.read()

class StreetAddressConvoManager(tva.TalkerReasonerConvoManager):
    def __init__(self: Self, ws_send_json, from_phone_number, forwarded_from_phone_number):
        talker_config: tva.TalkerConfig = tva.TalkerConfig(
            system_instructions=(
                f"{system_instructions_preamble}\n"

                "You need to collect the caller's street address.\n\n"

                f"{collecting_address_instructions}"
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
