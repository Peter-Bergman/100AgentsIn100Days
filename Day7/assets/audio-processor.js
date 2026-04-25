const DURATION = 5; // will record for 5 seconds
const AUDIO_SAMPLE_RATE = 16000; // 16kHz
const TOTAL_SAMPLES = DURATION * AUDIO_SAMPLE_RATE;

class AudioProcessor extends AudioWorkletProcessor {
    audio_chunks = [];
    postedAlready = false;
    process(inputs, outputs, parameters) {
        const input = inputs[0][0]; // first channel of first input
        // input is a Float32Array of raw PCM samples
        if (this.postedAlready){
            return false;
        }

        if (this.audio_chunks.length >= TOTAL_SAMPLES) {
            // const linear16Data = Int16Array.from(this.audio_chunks.map(datum => datum * 32767));
            // console.log("linear16Data");
            // console.log(linear16Data);

            const scaled_audio_chunks = this.audio_chunks.map(datum => Math.floor(datum * 32767)); // scaled to Int16 size values

            console.log("stringified");
            console.log(JSON.stringify(
                scaled_audio_chunks
            ));
            this.port.postMessage(scaled_audio_chunks)
            // console.log(JSON.stringify(linear16Data))

            // console.log("audio_chunks")
            // console.log(this.audio_chunks)
            this.postedAlready = true
        }
        else {
            const new_chunk = Array.from(input);
            this.audio_chunks = this.audio_chunks.concat(new_chunk);
        }

        


        // this.port.postMessage(linear16Data);
        return true;
    }
}

registerProcessor('audio-processor', AudioProcessor);
