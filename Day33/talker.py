import asyncio
from google import genai
import os
from typing import Awaitable, Callable, Dict, List, Self, Any

types = genai.types

system_prompt = (
    "You are a talking agent. Your job is to talk to a human on the phone and help them understand the Fourier Transform. "
    "You should ask callers questions to understand their background and tailor your explanations to them. "

    "You MUST speak briefly. Each of your responses MUST be 2 or fewer sentences. A single, simple sentence is ideal. "
    "In order to stay under the 2 sentence limit, you should break down concepts into small pieces and check for understanding often. "
    "You can use jargon, but you must ensure the caller understands the jargon by asking them questions. "
    "If they don't understand, you should explain the jargon in simpler terms. "
)

# gemini_api_key = os.getenv("GEMINI_API_KEY")

class Talker():
    client = genai.Client()
    model: str = "gemini-2.5-flash" # "gemma-4-26b-a4b-it"

    def __init__(self: Self, ws_send_json: Callable[[Dict], Awaitable[None]]):
        self.ws_send_json = ws_send_json
        self.client = genai.Client()
        self.chat: genai.chats.Chat = Talker.build_chat_from_client(self.client, self.model, system_prompt)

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
        system_prompt: str = system_prompt
    ) -> genai.chats.Chat:
        return client.chats.create(
            model=model,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                thinking_config=types.ThinkingConfig(thinking_budget=0) # indicates "reasoning" not allowed before generating response
            )
        )

    # def mk_model_msg_from_parts(self: Self, parts: genai.types.Part)
