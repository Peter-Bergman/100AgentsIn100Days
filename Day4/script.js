log = console.log.bind(console);
id = x => document.getElementById(x);

let myVad;
let convoState = "idle"; // idle, listening, processing, speaking

async function onStartConvo() {
    myVad = await vad.MicVAD.new({
        onSpeechStart: () => {
            console.log("Speech start detected");
        },
        onSpeechEnd: (audio) => {
            // do something with `audio` (Float32Array of audio samples at sample rate 16000)...
            log("Speech ended, samples:", audio.length);

            const wavBlob = float32ToWav(audio);
            const audioUrl = URL.createObjectURL(wavBlob); // create a URL for the WAV blob (can be used for downloading or playback)
            log("Audio URL:", audioUrl);

            addAudioToFormInput(wavBlob);

            htmx.trigger("#upload-form", "submit"); // trigger form submission to upload the audio file
        },
        onnxWASMBasePath:
        "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/",
        baseAssetPath:
        "https://cdn.jsdelivr.net/npm/@ricky0123/vad-web@0.0.29/dist/",
        // submitUserSpeechOnPause: true, // whether to call onSpeechEnd callback when user pauses/stops convo via GUI
    })
    myVad.start();
}

function onStopConvo() {
    if (myVad) {
        log("Stopping VAD...");
        myVad.pause();
        myVad._stream.getTracks().forEach(track => track.stop());
        log("Stopped VAD");
    }
    // stop the VAD and do any cleanup if necessary
}

function float32ToWav(samples, sampleRate = 16000) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);

  // WAV header
  const writeStr = (offset, str) => [...str].forEach((c, i) => view.setUint8(offset + i, c.charCodeAt(0)));
  writeStr(0, 'RIFF');
  view.setUint32(4, 36 + samples.length * 2, true);
  writeStr(8, 'WAVE');
  writeStr(12, 'fmt ');
  view.setUint32(16, 16, true);        // chunk size
  view.setUint16(20, 1, true);         // PCM format
  view.setUint16(22, 1, true);         // mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true); // byte rate
  view.setUint16(32, 2, true);         // block align
  view.setUint16(34, 16, true);        // bits per sample
  writeStr(36, 'data');
  view.setUint32(40, samples.length * 2, true);

  // Convert float32 → int16
  let offset = 44;
  for (let i = 0; i < samples.length; i++, offset += 2) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7FFF, true);
  }

  return new Blob([buffer], { type: 'audio/wav' });
}

function addAudioToFormInput(blob) {
    log("Adding audio to form input...");
    const fileInput = id("recorded_file");
    const dataTransfer = new DataTransfer();
    const file = new File([blob], "recording.wav", { type: "audio/wav" });
    dataTransfer.items.add(file);
    fileInput.files = dataTransfer.files;
    log("Audio added to form input:", fileInput.files[0]);
}