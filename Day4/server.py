import base64
from fasthtml.common import *
from groq import Groq
from agent import get_response_to_user_input
import os


TTS_MODEL = os.environ.get("TTS_MODEL", "canopylabs/orpheus-v1-english")

app, rt = fast_app()

def read_file(file_name: str) -> str:
    """
    Reads the content of a file and returns it as a string.

    Be very careful when using this function, as it can read any file that the server has access to.
    """
    with open(file_name, "r") as f:
        return f.read()
    
@rt
async def post_audio(recorded_file: UploadFile, request: Request):

    print("recorded_file", recorded_file)
    recorded_file_bytes = await recorded_file.read()

    transcription = transcribe(recorded_file_bytes)
    print("transcription", transcription)

    response = get_response_to_user_input(transcription)
    print("response", response)
    audio_response_bytes = dictate(response)

    return Audio(src=f"data:audio/wav;base64,{base64.b64encode(audio_response_bytes).decode()}", controls=True, autoplay=True, hidden=True, id="audio-player")

@rt("/")
def index():
    return Html(
        Head(
            Title("100 Agents in 100 Days - Day 4"),
            Script(src="https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/ort.wasm.min.js"),
            Script(src="https://cdn.jsdelivr.net/npm/@ricky0123/vad-web@0.0.29/dist/bundle.min.js"),
            ScriptX("./script.js"),
            Script(src="https://unpkg.com/htmx.org")
        ),
        Body(
            H1("100 Agents in 100 Days - Day 4"),
            NotStr(read_file("./index.html"))
        )
    )

def transcribe(audio_file_bytes: bytes, file_name: str = "audio.wav", content_type: str = "audio/wav"):
    client = Groq()
    transcription = client.audio.transcriptions.create(
      file=(file_name, audio_file_bytes, content_type), # Required audio file
      model="whisper-large-v3-turbo", # Required model to use for transcription
      prompt="Specify context or spelling",  # Optional
      response_format="verbose_json",  # Optional
      timestamp_granularities = ["word", "segment"], # Optional (must set response_format to "json" to use and can specify "word", "segment" (default), or both)
      language="en",  # Optional
      temperature=0.0  # Optional
    )
    return transcription.text

def dictate(text: str) -> bytes:
    client = Groq()
    audio_response = client.audio.speech.create(
        input=text, # Required text input to be converted to speech
        model=TTS_MODEL, # Required model to use for text-to-speech
        voice="autumn",
        response_format="wav" # wav is only option from Groq currently
    )
    return audio_response.read()

if __name__ == "__main__":
    serve()