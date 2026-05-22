import twiml_voice_agents as tva
from agent import Agent


def main():
    srvr = tva.Server(Agent)
    srvr.run()

if __name__ == "__main__":
    main()
