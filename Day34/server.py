import asyncio
from fastapi import FastAPI, Form, Response, WebSocket
import json
import os
from pyngrok import ngrok
from talker import Talker
from twilio.request_validator import RequestValidator
from twilio.twiml.voice_response import Connect, ConversationRelay, VoiceResponse
from typing import Self, Dict
import uvicorn

ws_url = os.getenv("NGROK_URL")  # e.g. "wss://abc123.ngrok.io/ws"
assert ws_url is not None, "NGROK_URL env var required, but missing"
twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN")
assert twilio_auth_token is not None, "TWILIO_AUTH_TOKEN env var required, but missing"
ngrok_auth_token = os.getenv("NGROK_AUTHTOKEN")

call_route = "/call"
ws_route = "/connect_action"

class Server(FastAPI):
    conversations: Dict[str, Talker] = {} # maps CallSid to Talker
    # Initialize the request validator
    twilio_signature_validator = RequestValidator(twilio_auth_token)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        app = self # sticking to naming conventions

        @app.post(call_route)
        async def call(From: str = Form(...), ForwardedFrom: str | None = Form(None), To: str = Form(...), CallSid: str = Form(...)):

            response = VoiceResponse()
            connect = Connect()
            connect.conversation_relay(
                url=ws_url,
                # welcome_greeting="Hey, I'm here to help you learn about the Fourier Transform!"
            )
            response.append(connect)


            print(response)
            return Response(content=str(response), media_type="application/xml")

        @app.websocket(ws_route)
        async def connect_action(websocket: WebSocket):
            print("ws headers", websocket.headers)
            signature = websocket.headers.get("X-Twilio-Signature")
            is_signature_legit = self.verify_twilio_signature(str(websocket.url), {}, signature)
            assert is_signature_legit, "Invalid Signature in X-Twilio-Signature HTTP header when opening WebSocket connection"
            await websocket.accept()
            setup_msg = await websocket.receive_text()
            setup_data = json.loads(setup_msg)
            print("setup_data", setup_data)
            call_sid = setup_data.get("callSid")
            from_phone_number = setup_data.get("from")


            talker: Talker = Talker(websocket.send_json, from_phone_number)
            self.conversations[call_sid] = talker

            while True:
                msg = await websocket.receive_text()
                msg_data = json.loads(msg)
                print("msg_data", msg_data)
                await talker.handle_msg(msg_data)


    async def run_async(self: Self):
        ngrok.set_auth_token(ngrok_auth_token)
        public_url = ngrok.connect(8000)
        print(f"Public URL: {public_url}")

        config = uvicorn.Config(self, host="0.0.0.0", port=8000)
        server = uvicorn.Server(config)
        await server.serve()

    def run(self: Self):
        asyncio.run(self.run_async())

    def verify_twilio_signature(self: Self, url: str, params: dict, signature: str) -> bool:
        # url_with_fixed_scheme = url.replace("wss://", "https://")
        # print("url_with_fixed_scheme", url_with_fixed_scheme)
        print("signature", signature)
        return self.twilio_signature_validator.validate(url, params, signature)


if __name__ == "__main__":
    srvr = Server()
    srvr.run()
