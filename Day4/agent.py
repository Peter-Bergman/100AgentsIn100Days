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
                    You are a helpful assistant. You provide preterite conjugations for Spanish verbs.
                    The user will provide you with an infinitive verb, and you will respond with the preterite conjugation of that verb for all pronouns (yo, tú, él/ella/usted, nosotros/nosotras, vosotros/vosotras, ellos/ellas/ustedes).
                    You must provide output with no markdown formatting. Your output must be ready for TTS.
                    If the user input is not a valid Spanish infinitive verb, respond with "Invalid input. Please provide a valid Spanish infinitive verb."
                """)
            },
            {
                "role": "user",
                "content": user_input
            }
        ]
    )
    return response.choices[0].message.content
