import asyncio
# from asyncio import Queue
import base64
from fasthtml.common import *
from google.cloud import speech
from gcp_worker import gcp_reader
import json
from queue import Queue
from threading import Thread

import struct


app, rt = fast_app(exts="ws") #FastHTML(exts="ws", routes=[WebSocketRoute("/ws-audio", on_audio_received)])

# app.mount("/static", StaticFiles(directory="static"), name='static')

audio_queue = Queue()

async def on_conn(ws):
    print("on_conn running...")
    t = Thread(target=gcp_reader, args=[ws.send, audio_queue], daemon=True)
    t.start()
    print("on_conn ran")

async def on_disconn(ws):
    print("on disconnect running")
    await asyncio.sleep(30)

async def ws_audio(ws: WebSocket):
    await ws.accept()
    await on_conn(ws)
    try:
        while True:
            data = await ws.receive_text()
            pcm_list = json.loads(data)
            print("max pcm_list", max(pcm_list))
            print("min pcm_list", min(pcm_list))
            raw_bytes = struct.pack(f'<{len(pcm_list)}h', *pcm_list)
            audio_queue.put(raw_bytes)
            # print("data from ws:", data[:20], "...")
    except Exception as e:
        print("Exception thrown in main ws loop", e)
        raise Exception("Exception thrown in main ws loop", e)
    finally:
        await on_disconn(ws)

app.routes.append(WebSocketRoute("/ws-audio", ws_audio))

# @app.ws("/ws-audio", conn=on_conn, disconn=on_disconn)
# async def on_message(data, send):
#     # decoded_data = base64.b64decode(data)
#     print("data from ws:", data[:20], "...")
#     await send("got your data!")


@app.get("/")
def index():
    return Titled(
        "Recording Raw Audio",
        Script(src="/assets/script.js")
    )

if __name__ == "__main__":
    serve()
