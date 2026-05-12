"""
FastHTML backend for home service contractor agent.
Provides HTTP endpoints for audio upload, transcription, intent classification, and TTS.
"""
import base64
import os
from fasthtml.common import *
from agent import process_user_input


# Create FastHTML app
app, rt = fast_app()

def read_file(file_path: str) -> str:
    """Safely read file content."""
    try:
        with open(file_path, "r") as f:
            return f.read()
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        return ""


@rt("/post_audio", methods=["POST"])
async def post_audio(recorded_file: UploadFile, request: Request):
    """
    Handle audio file upload and return agent response.

    Accepts: WAV audio file from frontend
    Returns: Response containing:
    - Transcript of user input
    - Agent's response text
    - Audio response (if TTS successful)
    """
    try:
        print("[Server] Received audio upload")

        # Read uploaded audio file
        audio_bytes = await recorded_file.read()
        print(f"[Server] Audio file size: {len(audio_bytes)} bytes")

        # Process with agent
        agent_result = process_user_input(audio_bytes)
        print(f"[Server] Agent processed: intent={agent_result.get('intent')}, error={agent_result.get('error')}")

        # Build response components
        transcript = agent_result.get("transcript", "")
        response_text = agent_result.get("response_text", "Error processing audio")
        response_audio = agent_result.get("response_audio")
        intent = agent_result.get("intent", "unknown")

        # Create audio element if TTS succeeded
        audio_element = ""
        if response_audio:
            audio_element = Audio(
                src=f"data:audio/wav;base64,{response_audio}",
                controls=True,
                autoplay=True,
                hidden=True,
                id="audio-response",
                hx_swap_oob="true"
            )

        # Return HTML response with HTMX out-of-band swap
        return (
            audio_element,
            Div(
                H3("User Transcript"),
                P(transcript, id="transcript-display"),
                H3("Detected Intent"),
                P(f"{intent}", id="intent-display"),
                H3("Agent Response"),
                P(response_text, id="response-display"),
                id="response-container",
                hx_swap_oob="true"
            )
        )

    except Exception as e:
        print(f"[Server] Error in post_audio: {e}")
        import traceback
        traceback.print_exc()
        return Div(
            P(f"Error: {str(e)}", style="color: red;"),
            id="response-container",
            hx_swap_oob="true"
        )


@rt("/")
def index():
    """
    Serve the main UI with audio capture and VAD logic.
    """
    return Html(
        Head(
            Title("Home Service Contractor Agent - Day 9"),
            Meta(charset="utf-8"),
            Meta(name="viewport", content="width=device-width, initial-scale=1"),
            Style("""
                body {
                    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                    max-width: 800px;
                    margin: 40px auto;
                    padding: 20px;
                    background: #f5f5f5;
                }
                .container {
                    background: white;
                    border-radius: 8px;
                    padding: 30px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }
                h1 {
                    color: #333;
                    margin-bottom: 10px;
                }
                .subtitle {
                    color: #666;
                    margin-bottom: 30px;
                    font-size: 14px;
                }
                .controls {
                    display: flex;
                    gap: 10px;
                    margin-bottom: 30px;
                    flex-wrap: wrap;
                }
                button {
                    flex: 1;
                    min-width: 120px;
                    padding: 12px 20px;
                    font-size: 16px;
                    border: none;
                    border-radius: 4px;
                    cursor: pointer;
                    transition: background 0.3s, opacity 0.3s;
                    font-weight: 500;
                }
                .btn-start {
                    background: #4CAF50;
                    color: white;
                }
                .btn-start:hover {
                    background: #45a049;
                }
                .btn-start:disabled {
                    background: #cccccc;
                    cursor: not-allowed;
                }
                .btn-stop {
                    background: #f44336;
                    color: white;
                }
                .btn-stop:hover {
                    background: #da190b;
                }
                .btn-stop:disabled {
                    background: #cccccc;
                    cursor: not-allowed;
                }
                .status {
                    display: inline-block;
                    padding: 8px 16px;
                    border-radius: 4px;
                    font-size: 14px;
                    font-weight: 500;
                    margin-bottom: 30px;
                }
                .status.idle {
                    background: #e0e0e0;
                    color: #333;
                }
                .status.listening {
                    background: #e3f2fd;
                    color: #1976d2;
                }
                .status.processing {
                    background: #fff3e0;
                    color: #f57c00;
                }
                .status.speaking {
                    background: #f3e5f5;
                    color: #7b1fa2;
                }
                .output-section {
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #e0e0e0;
                }
                .output-section h3 {
                    color: #666;
                    font-size: 14px;
                    text-transform: uppercase;
                    margin-bottom: 8px;
                    margin-top: 15px;
                }
                .output-section p {
                    background: #f9f9f9;
                    padding: 12px;
                    border-radius: 4px;
                    margin: 0;
                    color: #333;
                    line-height: 1.5;
                    font-size: 14px;
                }
                #audio-response {
                    margin: 10px 0;
                    width: 100%;
                }
            """),
            Script(src="https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.wasm.min.js"),
            Script(src="https://cdn.jsdelivr.net/npm/@ricky0123/vad-web@0.0.29/dist/bundle.min.js"),
            Script(src="./assets/script.js"),
            Script(src="https://unpkg.com/htmx.org")
        ),
        Body(
            Div(
                Div(
                    H1("🏠 Home Service Contractor Agent"),
                    P("Follow up with customers for online reviews, defer follow up to later, or dismiss.", cls="subtitle"),

                    Div(
                        Button("Start Listening", id="start-btn", cls="btn-start", onclick="onStartConvo()"),
                        Button("Stop Listening", id="stop-btn", cls="btn-stop", disabled=True, onclick="onStopConvo()"),
                        cls="controls"
                    ),

                    Div(id="status-display", cls="status idle"),

                    Form(
                        Input(type="file", id="recorded_file", name="recorded_file", accept="audio/*", hidden=True),
                        id="upload-form",
                        hx_post="/post_audio",
                        hx_encoding="multipart/form-data"
                    ),

                    Audio(id="audio-response", hidden=True, autoplay=True),

                    Div(
                        H3("User Transcript"),
                        P("(Waiting for input...)", id="transcript-display"),

                        H3("Detected Intent"),
                        P("(Waiting for processing...)", id="intent-display"),

                        H3("Agent Response"),
                        P("(Waiting for response...)", id="response-display"),

                        id="response-container",
                        cls="output-section"
                    ),

                    cls="container"
                )
            )
        )
    )


if __name__ == "__main__":
    serve()
