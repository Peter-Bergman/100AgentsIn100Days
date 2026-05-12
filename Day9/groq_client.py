"""
Groq API client for STT, LLM, and TTS operations for home service contractor agent.
"""
import os
import json
import io
from groq import Groq
from textwrap import dedent

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# # Define tool schema for contractor use cases
# CONTRACTOR_TOOLS = [
#     {
#         "type": "function",
#         "function": {
#             "name": "request_review",
#             "description": "Call the customer to request an online review for the service provided",
#             "parameters": {
#                 "type": "null"
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "punt",
#             "description": "Defer the follow-up call to a later time, no action needed now",
#             "parameters": {
#                 "type": "null",
#             }
#         },
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "dismiss",
#             "description": "Do not call this customer back for now; dismiss from follow-up list",
#             "parameters": {
#                 "type": "null",
#                 "additionalProperties": False
#             }
#         }
#     }
# ]

INTENT_CLASSIFICATION_RESPONSE_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "schema_name",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "intent": {
                    "enum": [
                        "get_customer_description",
                        "request_review",
                        "punt",
                        "dismiss"
                    ]
                }
            },
            "required": ["intent"],
            "additionalProperties": False
        },
    }
}


def transcribe_audio(audio_bytes: bytes) -> str:
    """
    Transcribe audio using Groq Whisper API.

    Args:
        audio_bytes: Raw audio data (WAV format)

    Returns:
        Transcribed text
    """
    try:
        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = "audio.wav"

        transcript = client.audio.transcriptions.create(
            file=(audio_file.name, audio_file, "audio/wav"),
            model="whisper-large-v3-turbo",
            language="en",
            temperature=0.0
        )

        return transcript.text
    except Exception as e:
        print(f"Error transcribing audio: {e}")
        raise


def synthesize_speech(text: str) -> bytes:
    """
    Synthesize speech using Groq Orpheus TTS API.

    Args:
        text: Text to convert to speech

    Returns:
        Audio bytes in WAV format
    """
    try:
        response = client.audio.speech.create(
            input=text,
            model="canopylabs/orpheus-v1-english",
            voice="autumn",
            response_format="wav"
        )
        return response.read()
    except Exception as e:
        print(f"Error synthesizing speech: {e}")
        raise


def classify_and_fill(user_text: str, system_prompt: str) -> dict:
    """
    Classify user intent and extract slots using Groq LLM with tool calling in strict mode.

    Args:
        user_text: User's transcribed input
        system_prompt: Optional system prompt to guide the LLM

    Returns:
        Dictionary with intent, slots, and response text
    """
    try:
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text}
        ]

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            # tools=CONTRACTOR_TOOLS,
            # tool_choice="required",
            response_format=INTENT_CLASSIFICATION_RESPONSE_SCHEMA,
            temperature=0.3
        )

        print("llm response:", response)

        # should be able to expect this format
        intent = json.loads(response.choices[0].message.content).get("intent")

        return intent

    except Exception as e:
        print(f"Error classifying intent: {e}")
        return {
            "intent": None,
            "slots": {},
            "response_text": f"Error processing request: {str(e)}",
            "error": str(e)
        }
