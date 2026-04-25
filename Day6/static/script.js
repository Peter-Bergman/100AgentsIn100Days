const AUDIO_SAMPLE_RATE = 16000; // 16kHz



document.addEventListener('DOMContentLoaded', async () => {
    let ws = new WebSocket(`/ws-audio`); // WebSocket
    // const log = console.log.bind(log);
    console.log("DOM loaded")
    ws.onopen = () => {
        console.log("websocket onopen callback running...")
        navigator.mediaDevices.getUserMedia({audio: true}).then(stream => {
            const audioContext = new AudioContext({ sampleRate: AUDIO_SAMPLE_RATE });
            const source = audioContext.createMediaStreamSource(stream);

            audioContext.audioWorklet.addModule('/static/audio-processor.js').then(() => {
                const workletNode = new AudioWorkletNode(audioContext, 'audio-processor');
                source.connect(workletNode);
    
                workletNode.port.onmessage = (event) => {
                    const pcmData = event.data; // Float32Array of samples
                    if (ws) {
                        const linear16Data = Int16Array.from(pcmData.map(datum => datum * 32767))
                        console.log(linear16Data.buffer);
                        
                        ws.send(linear16Data);
                    }
                    else {
                        console.error("WebSocket connection does not exist");
                    }
                }
                ws.onclose(closeEvent => {
                    console.log("WebSocket closed");
                    ws = undefined;
                });
            });
        });

        console.log("websocket onopen callback finished running");
    }
    console.log("onopen registered")
});
