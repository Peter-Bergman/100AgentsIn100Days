# Design Goal

1. Record audio
1. Enable user to submit audio
1. Transcribe via STT model
1. Spell out the transcription using NATO phonetic alphabet
1. Dictate to user the spelling of the transcription using NATO phonetic alphabet


# Setup
1. Set the GROQ_API_KEY environment variable (see https://console.groq.com/keys for key, requires login/sign-up)
1. Change TTS_MODEL, if desired. You might need to accept the terms of use (for the model). It was not fun.
1. Install python package dependencies
    1. Create virtual environment for packages. Run `python3 -m venv venv`
    1. Activate virtual environment. Run `source venv/bin/activate`
    1. Install packages from requirements.txt

# Usage Steps

1. Run `python3 server.py`
1. Open `http://127.0.0.1:5001/` in a web browser
1. Click *Start Recording* button
1. Say something
1. Click *Stop Recording* button. You should see an audio element appear on the screen.
1. Listen to the new audio element. You should hear what you just said.
1. Click the *Submit* button. You should see another audio element appear on the screen.
1. Listen to the new audio element. You should hear what you said (approximately) spelled out with the NATO phonetic alphabet.