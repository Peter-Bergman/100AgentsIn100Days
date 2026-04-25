import asyncio
import queue
from fasthtml.common import *
from google.cloud import speech

audio_queue = queue.Queue()

def audio_queue_generator():
    print("audio_queue_generator running...")
    while True:
        print("getting audio_chunk...")
        try:
            audio_chunk = audio_queue.get()
            request = speech.StreamingRecognizeRequest(audio_content=audio_chunk)
        except Exception as e:
            print("exception getting item from queue", e)
        print("yielding StreamingRecognizeRequest")
        yield request
    print("audio_queue_generator finished running")

speech_recognition_config = speech.RecognitionConfig(
    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
    sample_rate_hertz=16000,
    language_code="en-US",
)

streaming_config = speech.StreamingRecognitionConfig(
    config=speech_recognition_config,
    interim_results=True,
)

async def transcribe_audio(ws: WebSocket, loop: AbstractEventLoop):
    speech_client = speech.SpeechClient()
    print("Connected to SpeechClient")
    try:
        speech_responses = await loop.run_in_executor( None, speech_client.streaming_recognize, streaming_config, audio_queue_generator() )
        print("Got speech_responses", speech_responses)
    except Exception as e:
        print("Exception in transcribe_audio", e)
        raise Exception("Exception in transcribe_audio", e)
    print(type(speech_responses).__mro__)
    for speech_response in speech_responses:
        print("speech_response", speech_response)
    return speech_responses

async def publish_audio(ws: WebSocket):
    # for i in range(16000 // 512 + 100):
    data = await ws.receive_bytes()
    print(f"Received {len(data)} bytes, putting in audio_queue...")
    while True:
        # print("receiving bytes from ws...")
        data = await ws.receive_bytes()
        # print(f"Received {len(data)} bytes, putting in audio_queue...")
        audio_queue.put(data)

async def on_audio_received(ws: WebSocket):
    await ws.accept()

    loop = asyncio.get_running_loop()
    publish_task = asyncio.create_task( publish_audio(ws) )
    transcription_task = asyncio.create_task( transcribe_audio(ws, loop) )

    await asyncio.gather(transcription_task, publish_task)
    # loop.run_forever()

app = FastHTML(exts="ws", routes=[WebSocketRoute("/ws-audio", on_audio_received)])

app.mount("/static", StaticFiles(directory="static"), name='static')

rt = app.route

@app.get("/")
def index():
    return Titled(
        "100 Agents in 100 Days - Day 6",
        Head(
            Script(src="/static/script.js"),
        ),
        Body(
            Audio(id="audio-player", hidden=True, autoplay=True),
        )
    )

if __name__ == "__main__":
    serve()
