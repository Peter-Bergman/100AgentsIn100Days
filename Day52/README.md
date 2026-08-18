# How to Try Out Agent

1. Create a python virtual environment
1. Install python packages from `requirements.txt`
1. Configure env vars:
  * GEMINI_API_KEY={your gemini api key}
  * TWILIO_AUTH_TOKEN={your twilio auth token}
  * NGROK_AUTHTOKEN={your ngrok auth token}
  * USE_NGROK=1
  * DOMAIN={your ngrok domain}
1. Run `python3 tva_server.py`
1. Configure a Twilio phone number to use your ngrok domain with the path "/call" as its webhook handler
1. Call that Twilio phone number

# Areas for Improvement

## Handling Capitalization of Mid-Name Letters

The agent detected "McDonald" when I spelled it out as "capital m, c, capital d, o, n, a, l, d". I saw the agent say "McDonald" back to me in the logs.
However, it did not say it in a way good enough for an eyes-free user interface.
The agent did not indicate that the first "d" in "McDonald" was capitalized.

When integrated with some systems, it might be acceptable to capitalize all letters for certain function calls.
