const AUDIO_SAMPLE_RATE = 16000; // 16kHz



document.addEventListener('DOMContentLoaded', async () => {
    let ws = new WebSocket(`/ws-audio`); // WebSocket
    // const log = console.log.bind(log);
    console.log("DOM loaded")
    ws.onopen = () => {
        console.log("websocket onopen callback running...")
        // ws.send("Hello from the other side");
        navigator.mediaDevices.getUserMedia({audio: true}).then(stream => {
            const audioContext = new AudioContext({ sampleRate: AUDIO_SAMPLE_RATE });
            const source = audioContext.createMediaStreamSource(stream);

            audioContext.audioWorklet.addModule('/assets/audio-processor.js').then(() => {
                const workletNode = new AudioWorkletNode(audioContext, 'audio-processor');
                source.connect(workletNode);
    
                workletNode.port.onmessage = (event) => {
                    const pcmData = event.data; // Array of samples (should be on Int16 scale)
                    if (ws) {
                        // const linear16Data = Int16Array.from(pcmData)
                        // console.log(linear16Data);

                        // const dataToSendOverNetwork = btoa(String.fromCharCode(Uint8Array.from(linear16Data.buffer)));

                        ws.send(JSON.stringify(pcmData));
                    }
                    else {
                        console.error("WebSocket connection does not exist");
                    }
                };
                ws.onclose = (_, closeEvent) => {
                    console.log("WebSocket closed", closeEvent);
                    ws = undefined;
                };
            });
        });

        console.log("websocket onopen callback finished running");
    }
    console.log("onopen registered")
});
