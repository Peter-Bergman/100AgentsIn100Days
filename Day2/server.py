import base64
from fasthtml.common import *
from groq import Groq
import os
import unicodedata

TTS_MODEL = os.environ.get("TTS_MODEL", "canopylabs/orpheus-v1-english")

app, rt = fast_app(secret_key=None) # htmlkw=dict(csrf=False)

@rt("/script.js")
def get_script():
    with open("./script.js") as f:
        script_content = f.read()
    return Script(script_content)

@rt("/")
def home():
    with open("./index.html") as f:
        html_content = f.read()
    return html_content

@rt
async def post_audio(recorded_file: UploadFile, request: Request):
    print(request)

    print("recorded_file", recorded_file)
    recorded_file_bytes = await recorded_file.read()

    transcription = transcribe(recorded_file_bytes)
    print("transcription", transcription)

    char_names = get_character_names(transcription)
    print("char_names", char_names)
    char_names_str = ", ".join(char_names)
    print("char_names_str", char_names_str)

    # TODO: dictate the transcription back to the user using TTS and return the audio response as well
    audio_response = dictate(char_names_str)
    print("audio_response", dir(audio_response))

    return Tr(
        Td(Audio(src=f"data:audio/wav;base64,{base64.b64encode(audio_response).decode()}", controls=True, autoplay=True)),
        Td("No audio response yet")
    )

def transcribe(audio_file_bytes: bytes, file_name: str = "audio.webm", content_type: str = "audio/webm"):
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

def get_character_names(input_string: str):
    characters_in_input_str = list(input_string)
    character_names = [ nato_alphabet_dict.get(char.lower(), unicodedata.name(char)) for char in characters_in_input_str ]
    return character_names

nato_alphabet_dict = {
    "a": "alpha",
    "b": "bravo",
    "c": "charlie",
    "d": "delta",
    "e": "echo",
    "f": "foxtrot",
    "g": "golf",
    "h": "hotel",
    "i": "India",
    "j": "Juliett",
    "k": "kilo",
    "l": "Lima",
    "m": "Mike",
    "n": "November",
    "o": "Oscar",
    "p": "papa",
    "q": "Quebec",
    "r": "Romeo",
    "s": "sierra",
    "t": "tango",
    "u": "uniform",
    "v": "victor",
    "w": "whiskey",
    "x": "x-ray",
    "y": "yankee",
    "z": "zulu",
}


if __name__ == "__main__":
    serve()
