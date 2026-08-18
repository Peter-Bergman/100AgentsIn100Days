import twiml_voice_agents as tva
from typing import Self

def save_caller_name(first_name: str, last_name: str):
    print(f"First name: {first_name}")
    print(f"Last name: {last_name}")

class NameCollectionConvoManager(tva.TalkerReasonerConvoManager):
    def __init__(self: Self, ws_send_json, from_phone_number, forwarded_from_phone_number):
        talker_config: tva.TalkerConfig = tva.TalkerConfig(
            system_instructions=(
                "You are a friendly and professional receptionist\n"
                "You are speaking with callers over the phone. Keep your responses concise and natural — the caller hears everything you say (via text-to-speech).\n"
                "DO NOT USE MARKDOWN. It is unacceptable for users to hear \"asterisk\" and the like to convey lists and emphasis over the phone.\n"
                "You MUST make do with normal punctuation.\n"
                "You MUST speak briefly. Each of your responses SHOULD be 2 or fewer sentences.\n"
                "DO NOT USE LaTex. It is unacceptable for users to hear.\n"
                "\n"
                "You need to collect the caller's first name and last name.\n"
                "You must do this by saying,\n"
                "> Please, spell your first name.\n"
                "When the caller finishes spelling out their first name, you must reply,\n"
                "> I have your first name as {caller's first name, spelled back to them}. Is that correct?\n"
                "If the caller confirms, you must ask for their last name:\n"
                "> Please, spell your last name.\n"
                "When the caller finishes spelling out their last name, you must reply,\n"
                "> I have your last name as {caller's last name, spelled back to them}. Is that correct?\n"
                "After caller confirms their last name, make sure to save their first and last name using a function call."
            ),
            model="gemini-3.1-flash-lite",
            tools=[save_caller_name],
            enable_forward_to_voicemail_tool=False
        )
        super().__init__(ws_send_json, from_phone_number, forwarded_from_phone_number, talker_config)

        #TODO: maybe pre-load greetings and introduction to `self.history`

server = tva.ConversationRelayServer(NameCollectionConvoManager)

if __name__ == "__main__":
    server.run()
