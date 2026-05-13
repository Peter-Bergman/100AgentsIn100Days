from agent import Conversation
import asyncio
from claudette import *
from fastapi import FastAPI, Form
from fastapi.responses import Response
from pyngrok import ngrok
import os
from twilio.twiml.voice_response import VoiceResponse, Gather
import uvicorn


# client = Client(os.getenv("ANTHROPIC_API_KEY"))

app = FastAPI()

@app.post("/call")
async def call(From: str = Form(...), ForwardedFrom: str | None = Form(None), To: str = Form(...), CallSid: str = Form(...)):
    Conversation(
        from_num=From,
        forwarded_from_num=ForwardedFrom,
        to_num=To,
        call_sid=CallSid
    )

    response = VoiceResponse()
    gather = Gather(input="speech", action="/respond", method="POST")
    gather.say("Hello! Would you like to schedule an appointment?")
    response.append(gather)
    print(str(response))
    return Response(content=str(response), media_type="application/xml")

@app.post("/respond")
async def respond(SpeechResult: str = Form(...), CallSid: str = Form(...)):
    print("SpeechResult:", SpeechResult)
    conversation: Conversation = Conversation.load(CallSid)
    response_text = conversation.get_next_response(SpeechResult)

    response = VoiceResponse()
    gather = Gather(input="speech", action="/respond", method="POST", speechTimeout="2", timeout="3")
    gather.say(response_text)
    response.append(gather)
    print(str(response))
    return Response(content=str(response), media_type="application/xml")

async def main():
    ngrok.set_auth_token(os.getenv("NGROK_AUTHTOKEN"))
    public_url = ngrok.connect(8000)
    print(f"Public URL: {public_url}")

    config = uvicorn.Config(app, host="0.0.0.0", port=8000)
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    asyncio.run(main())
