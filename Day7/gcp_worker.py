from google.cloud import speech

config = speech.RecognitionConfig(
    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
    sample_rate_hertz=16000,
    language_code="en-US",
)

streaming_config = speech.StreamingRecognitionConfig(config=config)

client = speech.SpeechClient()

def queue_generator(q):
    while True:
        chunk = q.get()
        print("got chunk in queue_generator")
        if chunk is None:  # sentinel to stop
            return
        yield chunk

def gcp_reader(ws_send, audio_queue):
    print("running in gcp_reader...")

    tts_requests = (
        speech.StreamingRecognizeRequest(audio_content=chunk) for chunk in queue_generator(audio_queue)
    )

    tts_responses = client.streaming_recognize(
        config=streaming_config,
        requests=tts_requests,
    )

    print("iterating through tts_responses...")
    for tts_response in tts_responses:
        print("tts_response", tts_response)
        # ws_send(tts_response).result()
    print("iterated through tts_responses")

    print("gcp_reader ran")
