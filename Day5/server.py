from agent import get_response_to_user_input
import base64
from fasthtml.common import *
from groq import Groq

TTS_MODEL = os.environ.get("TTS_MODEL", "canopylabs/orpheus-v1-english")

# users = {}  # In-memory store for user data, keyed by session ID

async def on_audio_received(ws: WebSocket):
    await ws.accept()
    while True:
        data = await ws.receive_bytes()
        # if data == "END_OF_SPEECH":
        #     print(data)
        # elif type(data) is bytes:
        print(f"Received {len(data)} bytes")
        transcription = transcribe(data) if len(data) else None
        print(transcription)
        get_response_to_user_input(transcription)
        response = get_response_to_user_input(transcription)
        print("response:", response)
        audio_response_bytes = dictate(response)

        print(dir(ws))

        # await ws.send_bytes(audio_response_bytes)
        await ws.send_text(f"data:audio/wav;base64,{base64.b64encode(audio_response_bytes).decode()}")
        # await ws.send_text( to_xml(Audio(src=f"data:audio/wav;base64,{base64.b64encode(audio_response_bytes).decode()}", controls=True, autoplay=True, hidden=True, id="audio-player")) )
        # return Audio(src=f"data:audio/wav;base64,{base64.b64encode(audio_response_bytes).decode()}", controls=True, autoplay=True, hidden=True, id="audio-player")
        # print(data)

app = FastHTML(exts="ws", routes=[WebSocketRoute("/ws-audio", on_audio_received)])
rt = app.route

@rt("/")
def index():
    return Titled(
        "100 Agents in 100 Days - Day 5",
        Head(
            # Title("100 Agents in 100 Days - Day 5"),
            # Script(src="https://unpkg.com/htmx.org"),
            ScriptX("./script.js"),
        ),
        Body(
            NotStr(read_file("./index.html")),
            Form(id="upload-form", hx_post="/post_audio", hx_encoding="multipart/form-data", hx_target="#audio-player")(
                Input(type="file", id="recorded_file", name="recorded_file", accept="audio/*", hidden=True)
            ),
            Audio(id="audio-player", hidden=True, autoplay=True),


            # # TODO: remove
            # Div(
            #     Div(Ul(
            #         *[Li(msg) for msg in msgs],
            #         id="msg-list"
            #     )),
            #     Form(
            #         Input(id="msg", name="msg"),
            #         id="form",
            #         ws_send=True,
            #     ),
            #     hx_ext="ws",
            #     ws_connect="/ws"
            # )


        )
    )

# @app.get('/')
# def home():
#     cts = Div(
#         Div(id='notifications'),
#         Form(Input(id='msg'), id='form', ws_send=True),
#         hx_ext='ws', ws_connect='/ws')
#     return Titled('Websocket Test', cts)

def read_file(file_name: str) -> str:
    """
    Reads the content of a file and returns it as a string.

    Be very careful when using this function, as it can read any file that the server has access to.
    """
    with open(file_name, "r") as f:
        return f.read()

async def on_connect(ws, send):
    print("WebSocket connected")
    # if "user_id" not in session:
    users[str(id(ws))] = send #str(uuid.uuid4())  # Assign a unique user ID
    await send(Div("Welcome to the WebSocket server!", id="welcome-msg"))

async def on_disconnect(ws):
    users.pop(str(id(ws)), None)
    print("WebSocket disconnected")
    # await send(Div("Goodbye from the WebSocket server!", id="goodbye-msg"))

# TODO: remove
msgs = []

@app.get("/msgs")
def get_msgs():
    return msgs

# @app.ws("/ws", conn=on_connect, disconn=on_disconnect)
# async def on_message(ws, data, send):
#     msg = data.get("msg")
#     print("Received message:", msg)
#     msgs.append(msg)
#     for user_id, user_send in users.items():
#         await user_send( Div( Li(f"Echo: {msg}"), hx_swap_oob="beforeend:#msg-list" ) )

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
