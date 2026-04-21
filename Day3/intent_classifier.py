from groq import Groq
# import instructor
# from pydantic import BaseModel
from textwrap import dedent
from typing import List, Literal

tool_call_schema = [
    {
        "type": "function",
        "function": {
            "name": "Greeting",
            "description": "used when the user is saying hello or goodbye",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "Help",
            "description": "used when the user is asking for assistance, seems confused about how to use the system, or when no other intent seems to fit",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "ScheduleOnline",
            "description": "used when the user indicates that they want to schedule an appointment, online",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "RecordVoicemail",
            "description": "used when the user indicates that they want to record a voicemail",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False
            }
        }
    }
]

# client = instructor.from_groq(Groq(), mode=instructor.Mode.JSON)
client = Groq()

def get_intent(input_msgs: List[str]):
    system_msg = {
        "role": "system",
        "content": dedent("""
            You are an intent classifier. You must call one of the tools provided based on the user's intent. Only call a tool if you are confident that the user's intent matches the description of the tool. If you are not sure, call the Help tool.
        """)
    }
        # You will be given a list of messages from a user, and you will classify the user's intent into one of the following categories:
        # * Greeting
        #     * used when the user is saying hello or goodbye
        # * Help
        #     * used when the user is asking for assistance
        #     * used when the user seems confused about how to use the system
        #     * used when no other intent seems to fit
        # * Schedule Online
        #     * used when the user indicates that they want to schedule an appointment, online
        # * Record Voicemail
        #     * used when the user indicates that they want to record a voicemail
    # """
    all_msgs = [system_msg] + input_msgs
    for attempt in range(3):
        try:
            return client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=all_msgs,
                tools=tool_call_schema,
            )
        except Exception as e:
            print(e)
            print(f"Attempt {attempt + 1} failed: {e}")
            continue
    raise RuntimeError("Failed to get intent after 3 attempts")

"""
==================================
Convo loop for testing
==================================
"""

def get_response_to_user_input(user_input: str = input("User: ")):
    user_msg = {
        "role": "user",
        "content": user_input
    }
    intent = get_intent([user_msg])
    return dispatch(intent)

def main():
    while True:
        print(get_response_to_user_input())

def greet_user():
    return "Hello!"

def help_user():
    return "I'm here to help! You can ask me to schedule an appointment online, record a voicemail, or just say hello!"

def schedule_online():
    return "I just sent you a text with a link to schedule an appointment online. Please check your messages!"

def begin_record_voicemail():
    return "Recording voicemail...beep..."

tool_call_mapping = {
    "Greeting": greet_user,
    "Help": help_user,
    "ScheduleOnline": schedule_online,
    "RecordVoicemail": begin_record_voicemail
}

def dispatch(chat_completion):
    tool_calls = chat_completion.choices[0].message.tool_calls
    assert len(tool_calls) <= 1, "Multiple tool calls detected in the response."
    assert len(tool_calls) > 0, "No tool call detected in the response."

    tool_call = chat_completion.choices[0].message.tool_calls[0]
    tool_name = tool_call.function.name
    # print("tool_call", tool_call)
    if tool_name in tool_call_mapping:
        # print(f"Dispatching tool call: {tool_name}")
        return tool_call_mapping[tool_name]()
    else:
        raise Exception(f"Received tool call for unknown tool: {tool_call['function']['name']}")


if __name__ == "__main__":
    main()
