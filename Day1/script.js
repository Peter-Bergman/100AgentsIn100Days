id = val => document.getElementById(val);
let log = console.log.bind(console);
let recorder;

const ul = id("ul");

let lastRecordedBlob;


function onStartRecording() {
    let audio_chunks = [];
    navigator.mediaDevices.getUserMedia( { audio: true } ).then(_stream => {
        recorder = new MediaRecorder(_stream);
        recorder.ondataavailable = e => {
            audio_chunks.push(e.data);
            if(recorder.state == 'inactive') {
                lastRecordedBlob = new Blob(audio_chunks, {type: "audio/webm"});
                const url = URL.createObjectURL(lastRecordedBlob);

                // make input audio playback
                const li = document.createElement('li');
                const audioTag = document.createElement("audio");
                const hyperlink = document.createElement('a');

                audioTag.controls = true;
                audioTag.src = url;
                hyperlink.href = url;
                hyperlink.download = "input-audio.mp3"

                // add playback elements to page
                li.appendChild(audioTag);
                li.appendChild(hyperlink);
                ul.appendChild(li);
                _stream.getTracks().forEach(t => t.stop())
            }
        };
        log("got media successfully");

        log("starting audio recording...");
        recorder.start()
    }).catch(log);
}

function onStopRecording() {
    log("stopping recording...");
    recorder.stop();
    log("stopped recording");
}

function onSubmit() {
    log("submitting recording...");

    let fd = new FormData();
    fd.append("audio", lastRecordedBlob);
    log(fd.get("audio"));

    fetch("/submit_audio", {method: "POST", body: fd}).then(resp => log(resp.text())).then(() => {
        log("submitted recording successfully")
    }).catch(log)
}

log("Ran script successfully")

