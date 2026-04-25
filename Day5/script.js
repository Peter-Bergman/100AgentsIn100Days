log = console.log.bind(console);
id = document.getElementById.bind(document);

let mediaRecorder;
let ws = new WebSocket(`/ws-audio`);; // WebSocket
let audioChunks = [];


document.addEventListener('DOMContentLoaded', function() {
    ws.onopen = (event => {
        log("Opening web socket");
        navigator.mediaDevices.getUserMedia({ audio: true }).then(stream => {

            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.ondataavailable = event => {
                // Send audio data to server via web socket
                // log(event);
                audioChunks.push(event.data);

                if (mediaRecorder.state === "inactive") {
                    let audioBlob = new Blob(audioChunks, {type: "audio/webm"});
                    
                    ws.send(audioBlob);


                    // stream.getTracks().forEach(track => track.stop());
                    // addAudioToFormInput(audioBlob);
                    // htmx.trigger("#upload-form", "submit"); // trigger form submission to upload the audio file

                    // reset audioChunks
                    audioChunks = []
                }
            };

            document.addEventListener("keydown", event => {
                if (event.key === "`" && !event.repeat) onStartRecording(ws)
            });
            document.addEventListener("keyup", event => {
                if (event.key === "`") onStopRecording(ws)
            });

        }).catch(error => {
            log("Error trying to record audio:", error);
        });

    });
    ws.onmessage = event => {
        log("New Message from Server:", event);

        const audioTag = document.createElement('audio');
        audioTag.controls = true;
        audioTag.src = event.data;
        audioTag.autoplay = true;
        document.body.appendChild(audioTag);
    }
    ws.onclose = event => {
        log("Closing web socket", event);
    }
    ws.onerror = event => {
        log("WebSocket error", error);
    }

});

function onStartRecording() {
    // if (ws.state === "CLOSED") {
    //     ws = new WebSocket(`/ws-audio`);
    // }
    mediaRecorder.start(250);
}

function onStopRecording() {
    mediaRecorder.stop()
}
