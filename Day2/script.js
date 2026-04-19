console.log("Running script...");

id = val => document.getElementById(val);
const log = console.log.bind(console);

let tbody;

document.addEventListener('DOMContentLoaded', function() {
    tbody = id("audio-table-body");
    log("Got table body:", tbody);
});

let mediaRecorder;

function onStartRecording() {
    let audioChunks = [];
    log("Recording started");
    navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {
        mediaRecorder = new MediaRecorder(stream);
        mediaRecorder.start();

        mediaRecorder.ondataavailable = event => {
            audioChunks.push(event.data);


            if (mediaRecorder.state === 'inactive') {
                const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                const url = URL.createObjectURL(audioBlob);

                stream.getTracks().forEach(track => track.stop());
                addAudioToTable(url);
                addAudioToFormInput(audioBlob);
                // TODO: add audio to file input for submission
            }
        };

        // mediaRecorder.addEventListener("stop", onStopRecording);
    }).catch(error => {
        log("Error recording:", error);
    });
}

function onStopRecording() {
    log("Stopping recording...");
    mediaRecorder.stop();
    log("Recording stopped");
}

function onSubmit() {
    log("Submitting recording...");
}

function addAudioToTable(url) {
    const audioTag = document.createElement('audio');
    const hyperlink = document.createElement('a');
    const tblRow = document.createElement('tr');
    const audioCell = document.createElement('td');
    const linkCell = document.createElement('td');

    audioTag.controls = true;
    audioTag.src = url;
    hyperlink.href = url;
    hyperlink.download = true;
    hyperlink.textContent = url;
    
    audioCell.appendChild(audioTag);
    linkCell.appendChild(hyperlink);
    tblRow.appendChild(audioCell);
    tblRow.appendChild(linkCell);

    log("Getting table body:", tbody);
    tbody.appendChild(tblRow);
}

function addAudioToFormInput(blob) {
    log("Adding audio to form input...");
    const fileInput = id("recorded_file");
    const dataTransfer = new DataTransfer();
    const file = new File([blob], "recording.webm", { type: "audio/webm" });
    dataTransfer.items.add(file);
    fileInput.files = dataTransfer.files;
    log("Audio added to form input:", fileInput.files[0]);
}

log("Ran script successfully")