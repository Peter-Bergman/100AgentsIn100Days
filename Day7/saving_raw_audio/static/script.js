const AUDIO_SAMPLE_RATE = 16000; // 16kHz

let audio_chunks = new Int16Array()

document.addEventListener('DOMContentLoaded', async () => {
    console.log("DOM loaded")
    navigator.mediaDevices.getUserMedia({audio: true}).then(stream => {
        const audioContext = new AudioContext({ sampleRate: AUDIO_SAMPLE_RATE });
        const source = audioContext.createMediaStreamSource(stream);

        audioContext.audioWorklet.addModule('/static/audio-processor.js').then(() => {
            const workletNode = new AudioWorkletNode(audioContext, 'audio-processor');
            source.connect(workletNode);

            workletNode.port.onmessage = (event) => {
                const pcmData = event.data; // Float32Array of samples
                const linear16Data = Int16Array.from(pcmData.map(datum => datum * 32767));
                console.log(linear16Data.buffer);

                let combined = new Int16Array(audio_chunks.length + linear16Data.length);
                combined.set(audio_chunks, 0);
                combined.set(linear16Data, audio_chunks.length);

                audio_chunks = combined;
            };
        });
    });

    console.log("websocket onopen callback finished running");
});
