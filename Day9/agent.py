"""
Core agent logic for home service contractor follow-up.
Handles intent routing, tool execution, and response generation.
"""
from groq_client import (
    transcribe_audio,
    synthesize_speech,
    classify_and_fill
)
from textwrap import dedent
import base64

# System prompt for the LLM
SYSTEM_PROMPT = dedent("""
    You are a professional home service contractor assistant specializing in customer follow-ups.
    Your primary responsibilities are:
    1. Request online reviews from satisfied customers
    2. Defer calls to more convenient times if needed
    3. Dismiss customers from follow-up when appropriate

    Interaction Guidelines:
    - Be professional, friendly, and respectful
    - Keep responses brief and natural (this is a voice agent)
    - Use conversational tone, avoid robotic language
    - Prioritize satisfaction and convenience

    The three main actions you support are:
    - request_review: Call customer to request an online review
    - punt: Defer the follow-up call to a later time
    - dismiss: Remove customer from follow-up list for now

    Always call one of these tools based on the user's input. Extract customer_id
    from context if not explicitly provided. If the user hasn't provided a customer_id
    and you can't infer it, ask for it in your response.
""")


def process_user_input(audio_bytes: bytes) -> dict:
    """
    Main orchestration function: transcribe → classify → respond → synthesize.

    Args:
        audio_bytes: Raw audio data from user

    Returns: intent string
    """
    result = {
        "transcript": None,
        "intent": None,
        "response_text": None,
        "response_audio": None,
        "error": None
    }

    try:
        # Step 1: Transcribe audio
        print("[Agent] Transcribing audio...")
        transcript = transcribe_audio(audio_bytes)
        result["transcript"] = transcript
        print(f"[Agent] Transcribed: {transcript}")

        # Step 2: Classify intent and fill slots
        print("[Agent] Classifying intent...")
        intent = classify_and_fill(transcript, SYSTEM_PROMPT)
        print(f"[Agent] Intent: {intent}")

        # Step 3: Handle the intent and generate response
        response_text = handle_intent(
            intent
        )
        result["response_text"] = response_text
        print(f"[Agent] Response: {response_text}")

        # Step 4: Synthesize speech response
        print("[Agent] Synthesizing speech...")
        try:
            audio_response = synthesize_speech(response_text)
            result["response_audio"] = base64.b64encode(audio_response).decode('utf-8')
            print("[Agent] Speech synthesized successfully")
        except Exception as e:
            print(f"[Agent] TTS error: {e}, continuing without audio")
            result["response_audio"] = None

        return result

    except Exception as e:
        result["error"] = str(e)
        result["response_text"] = "I encountered an error processing your request. Please try again."
        print(f"[Agent] Error: {e}")
        return result


def handle_intent(intent: str) -> str:
    """
    Route to appropriate handler based on classified intent.

    Args:
        intent: Classified intent name

    Returns:
        Response text to provide to user
    """

    # TODO: remove hard-coded customer_id
    customer_id = "+1(312)123-4567"

    if intent == "request_review":
        return handle_request_review(customer_id)
    elif intent == "punt":
        return handle_punt(customer_id)
    elif intent == "dismiss":
        return handle_dismiss(customer_id)
    elif intent == "get_customer_description":
        return get_customer_description(customer_id)
    else:
        raise Exception("Unsure how to handle user's intent")


def handle_request_review(customer_id: str) -> str:
    """
    Handle request_review action: prepare to call customer for online review.

    Args:
        customer_id: Customer to call

    Returns:
        Confirmation message
    """
    return (
        f"Understood. Calling customer {customer_id}..."
    )


def handle_punt(customer_id: str) -> str:
    """
    Handle punt action: defer follow-up to later.

    Args:
        customer_id: Customer to defer

    Returns:
        Confirmation message
    """
    return (
        f"Got it. We can follow up later with customer {customer_id}, if the timing is right."
    )


def handle_dismiss(customer_id: str) -> str:
    """
    Handle dismiss action: remove customer from follow-up list.

    Args:
        customer_id: Customer to dismiss

    Returns:
        Confirmation message
    """
    return (
        f"Understood. Customer {customer_id} has been dismissed from the follow-up list."
    )


def get_customer_description(customer_id: str) -> str:
    """
    Handle unrecognized intents.

    Args:
        customer: Customer data

    Returns:
        Fallback response message
    """
    return f"Customer {customer_id} - would you like to call them for an online review, keep them on this list for now, or dismiss?"
