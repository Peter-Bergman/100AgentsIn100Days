class AudioProcessor extends AudioWorkletProcessor {
    process(inputs, outputs, parameters) {
        const input = inputs[0][0]; // first channel of first input
        // input is a Float32Array of raw PCM samples
        this.port.postMessage(input);
        return true;
    }
}

registerProcessor('audio-processor', AudioProcessor);
