from fasthtml.common import *

app, rt = fast_app(secret_key=None)

@rt
def get_script():
    with open("./script.js") as f:
        script_content = f.read()
    return Script(script_content)

@rt
def home():
    return Div(
        get_record_button(),
        Ul(id="ul"),
        script
    )

@rt
def get_record_button():
    return Button("Record", id="record-btn", hx_get=stop_recording_button, hx_target="#record-btn", hx_swap="outerHTML", onclick="onStartRecording()")

@rt
def submit_button():
    return Button("Submit", id="submit-btn", hx_post=submit_audio, hx_target="#submit-btn", hx_swap="outerHTML")

@rt
def stop_recording_button():
    return Button("Stop recording", id="stop-recording-btn", hx_get=submit_button, hx_target="#stop-recording-btn", hx_swap="outerHTML", onclick="onStopRecording()")


