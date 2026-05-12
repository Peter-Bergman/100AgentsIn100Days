import asyncio
import os
from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.responses import Response
from pyngrok import ngrok
from claudette import *
from twilio.twiml.voice_response import VoiceResponse, Gather
import uvicorn
from booking_tools import create_booking_at_time, get_current_time


load_dotenv()

conversations = {} # keyed by Twilio's CallSid
# client = Client(os.getenv("ANTHROPIC_API_KEY"))

app = FastAPI()

system_prompt = (
    "You are a helpful assistant who answers questions in a concise manner. "
    "You are speaking to a human over the phone, so keep your responses short and to the point. "
    "You should require users to provide times in the Central Time Zone. "
    "If a user provides a time that is not in the Central Time Zone, you should ask them to provide a time that is in the Central Time Zone. "
    "If you are unsure what year to schedule an appointment in, you can use your tools to determine the current date and time and schedule an appointment for the next occurrence of the specified time. "
    # "You should tell short jokes whenever possible. Keep it clean, please and thank you. "
)

@app.post("/call")
async def call(To: str = Form(...), From: str = Form(...), CallSid: str = Form(...)):
    # conversations[CallSid] = Chat("claude-haiku-4-5", client, sp=system_prompt)
    conversations[CallSid] = Chat("claude-haiku-4-5", sp=system_prompt, tools=[create_booking_at_time, get_current_time])
    response = VoiceResponse()
    gather = Gather(input="speech", action="/respond", method="POST")
    gather.say("Hello! What can I help you with today?")
    response.append(gather)
    print(str(response))
    return Response(content=str(response), media_type="application/xml")

@app.post("/respond")
async def respond(SpeechResult: str = Form(...), CallSid: str = Form(...)):
    print(SpeechResult)
    conversation: Chat = conversations.get(CallSid)

    if not conversation:
        raise Exception("No conversation established for that CallSid")

    llm_responses = conversation.toolloop(SpeechResult)

    for llm_response in llm_responses:
        print(f"llm_response ({type(llm_response)}): {llm_response}")
        # print(f"llm_response ({type(llm_response)}): {llm_response}")
        # if llm_response.stop_reason == "end_turn":
        #     print("stop_reason end_turn")
        #     response_text = llm_response.content[0].text
        # elif llm_response.stop_reason == "tool_use":
        #     print("stop_reason tool_use")
        #     continue
    # llm_responses.value

    response_text = llm_responses.value[-1]["content"][0]["text"]
    print(f"response_text ({type(response_text)}): {response_text}")

    response = VoiceResponse()
    gather = Gather(input="speech", action="/respond", method="POST")
    gather.say(response_text)
    response.append(gather)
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
