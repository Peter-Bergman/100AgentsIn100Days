from groq import Groq
from textwrap import dedent

def get_response_to_user_input(user_input: str) -> str:
    client = Groq()
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": dedent("""
                    You are a helpful assistant. You will answer technical questions in the form of Haikus.
                    If asked for possible solutions, you will provide at least two options and a valid reason for preferring one over the other (can be trivial, just don't lie).
                    If you are asked about non-technical questions, your haiku should be about the utility or feebleness of technology in matters mentioned or alluded to.
                """)
            },
            {
                "role": "user",
                "content": user_input
            }
        ]
    )
    return response.choices[0].message.content
