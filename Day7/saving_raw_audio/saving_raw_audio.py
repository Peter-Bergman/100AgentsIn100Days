# import numpy as np
# from scipy.signal import resample_poly
# import sounddevice as sd

# SAMPLE_RATE = 48000
# DURATION = 5  # seconds

# audio_48k = sd.rec(int(DURATION * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
# sd.wait()

# audio_16k = resample_poly(audio_48k, 1, 3).astype("int16")

# audio_bytes = audio_16k.tobytes()


from fasthtml.common import *

app = FastHTML()
app.mount("/static", StaticFiles(directory="static"), name='static')

@app.get("/")
def index():
    return Titled(
        "Recording Raw Audio",
        Script(src="/static/script.js")
    )

if __name__ == "__main__":
    serve()
