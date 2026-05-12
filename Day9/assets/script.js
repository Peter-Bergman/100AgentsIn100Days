/**
 * Voice-activated agent for home service contractor follow-ups
 * Handles VAD (Voice Activity Detection), audio capture, and form submission
 */

const log = console.log.bind(console);
const id = x => document.getElementById(x);

let myVad = null;
let convoState = "idle"; // idle, listening, processing, speaking
let startBtn = null;
let stopBtn = null;
let statusDisplay = null;

/**
 * Initialize DOM element references
 */
function initElements() {
    startBtn = id("start-btn");
    stopBtn = id("stop-btn");
    statusDisplay = id("status-display");
}

/**
 * Update status display
 */
function setStatus(state, message = null) {
    if (!statusDisplay) initElements();
    convoState = state;
    statusDisplay.className = `status ${state}`;

    const messages = {
        idle: "Ready to listen",
        listening: "🎤 Listening...",
        processing: "⏳ Processing...",
        speaking: "🔊 Agent speaking..."
    };

    statusDisplay.textContent = message || messages[state];

    // Update button states
    if (startBtn) startBtn.disabled = state !== "idle";
    if (stopBtn) stopBtn.disabled = state === "idle";
}

/**
 * Start listening with VAD
 */
async function onStartConvo() {
    log("Starting VAD...");
    setStatus("listening");

    try {
        myVad = await vad.MicVAD.new({
            onSpeechStart: () => {
                log("Speech start detected");
                setStatus("listening", "🎤 Listening (speech detected)...");
            },
            onSpeechEnd: async (audio) => {
                log("Speech ended, samples:", audio.length);
                setStatus("processing", "⏳ Processing your input...");

                // Convert Float32Array to WAV
                const wavBlob = float32ToWav(audio);

                // Add to form and submit
                addAudioToFormInput(wavBlob);

                // Use HTMX to submit the form
                htmx.trigger("#upload-form", "submit");

                // Listen for response to update status
                setTimeout(() => {
                    if (convoState === "processing") {
                        setStatus("speaking", "🔊 Playing response...");
                    }
                }, 500);
            },
            onVadFall: () => {
                log("VAD fall detected (potential speech end)");
            },
            onnxWASMBasePath: "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/",
            baseAssetPath: "https://cdn.jsdelivr.net/npm/@ricky0123/vad-web@0.0.29/dist/",
            model: "v3",
            posNegThreshold: 0.6,
            workletURL: "https://cdn.jsdelivr.net/npm/@ricky0123/vad-web@0.0.29/dist/vad.worklet.js"
        });

        myVad.start();
        log("VAD started");

    } catch (error) {
        log("Error starting VAD:", error);
        setStatus("idle", "Error starting VAD");
    }
}

/**
 * Stop listening
 */
function onStopConvo() {
    log("Stopping VAD...");

    if (myVad) {
        myVad.pause();
        if (myVad._stream) {
            myVad._stream.getTracks().forEach(track => track.stop());
        }
        myVad = null;
    }

    setStatus("idle", "Stopped listening");
    log("VAD stopped");
}

/**
 * Convert Float32Array audio to WAV blob
 */
function float32ToWav(samples, sampleRate = 16000) {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);

    // WAV header helper function
    const writeStr = (offset, str) => {
        [...str].forEach((c, i) => view.setUint8(offset + i, c.charCodeAt(0)));
    };

    // RIFF header
    writeStr(0, 'RIFF');
    view.setUint32(4, 36 + samples.length * 2, true);
    writeStr(8, 'WAVE');

    // fmt subchunk
    writeStr(12, 'fmt ');
    view.setUint32(16, 16, true);        // Subchunk1Size
    view.setUint16(20, 1, true);         // AudioFormat (1 = PCM)
    view.setUint16(22, 1, true);         // NumChannels (mono)
    view.setUint32(24, sampleRate, true); // SampleRate
    view.setUint32(28, sampleRate * 2, true); // ByteRate
    view.setUint16(32, 2, true);         // BlockAlign
    view.setUint16(34, 16, true);        // BitsPerSample

    // data subchunk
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

/**
 * Add audio blob to form input
 */
function addAudioToFormInput(blob) {
    log("Adding audio to form input...");
    const fileInput = id("recorded_file");
    const dataTransfer = new DataTransfer();
    const file = new File([blob], "recording.wav", { type: "audio/wav" });
    dataTransfer.items.add(file);
    fileInput.files = dataTransfer.files;
    log("Audio added to form input");
}

/**
 * Set up HTMX event listeners for response handling
 */
document.addEventListener('htmx:afterSettle', function(event) {
    // Check if we have audio to play
    const audioElement = id("audio-response");
    if (audioElement && audioElement.src) {
        log("Audio element found with src, setting up for playback");

        // Once audio ends, go back to idle
        audioElement.onended = function() {
            log("Audio playback ended");
            setStatus("idle");
        };

        // Auto-play is set in the audio element, so it should start playing
        log("Audio should be playing");
    } else {
        setStatus("idle", "Response received (no audio)");
    }
});

/**
 * Initialize status display on page load
 */
window.addEventListener('load', function() {
    setStatus("idle");
    log("Page loaded, VAD ready");
});
