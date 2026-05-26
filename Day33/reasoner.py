import asyncio
from google import genai
import os
from typing import Awaitable, Callable, Dict, List, Self, Any

types = genai.types

system_prompt = (
    "Your job is to classify the caller's current understanding of concepts underlying the Fourier Transform. "
    "You should also keep a list of details about how the caller has learned which might help the caller learn more in the future. "
)

class Talker():
    client = genai.Client()
    model: str = "gemini-2.5-flash" # "gemma-4-26b-a4b-it"

    def __init__(self: Self):
        self.client = genai.Client()
        self.chat: genai.chats.Chat = Talker.build_chat_from_client(self.client, self.model, system_prompt)