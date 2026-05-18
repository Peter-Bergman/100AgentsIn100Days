import twiml_voice_agents as tva
from agent import PrepositionQuizAgent

def main():
    srvr = tva.Server(PrepositionQuizAgent, language="es-MX", voice="Polly.Mia", speech_rate="x-slow")
    srvr.run()

if __name__ == "__main__":
    main()
