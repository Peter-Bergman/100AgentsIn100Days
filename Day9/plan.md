This agent will help sole proprietor home service (like HVAC) contractors follow up on missed calls, confirm appointments scheduled online, follow up with customers to request online reviews, and schedule reminders to handle administrative tasks like invoices.

# Plan: Groq-powered Home Service Contractor Agent (Day9)

## TL;DR

Build a FastHTML-based voice agent for home service contractors that combines **VAD-based audio input** (Day4 UI pattern) with a **Groq-powered backend** featuring STT (Whisper), intent classification and slot filling (LLM + tool calling in strict mode), and TTS (Orpheus). Simple FastHTML architecture, GET route for loading site, POST for sending audio, supporting use cases: calling back customer to ask for online review, deciding not to call back customer (dismiss), and deciding to possibly call customer to ask for online review at a later time (punt).

---

## Steps

### Phase 1: Project Setup & Architecture Definition
1. Create `Day9/server.py` structure with FastHTML app
2. Create `Day9/agent.py` for core agent logic (intent routing, tool execution)
3. Create `Day9/groq_client.py` for Groq API integration (STT, LLM, TTS)
4. Create `Day9/assets/script.js` for audio capture + VAD logic (adapted from Day4)
5. Create `Day9/requirements.txt` with FastHTML, groq-sdk, and dependencies

### Phase 2: Groq API Integration (`groq_client.py`)
6. Implement `transcribe_audio(audio_bytes: bytes) -> str` using Groq Whisper (`whisper-large-v3-turbo`)
7. Implement `synthesize_speech(text: str) -> bytes` using Groq Orpheus TTS (select appropriate voice)
    - return audio bytes
8. Implement `classify_and_fill(user_text: str) -> dict` using Groq LLM with tool calling (strict mode):
    - Define tool schema for contractor use cases (request_review, punt, dismiss)
    - Call Groq with function_call mode
    - Parse and validate tool calls with strict schema enforcement
    - Extract slots (customer_id) from tool parameters
9. Add error handling and retry logic for API calls

### Phase 3: Agent Core Logic (`agent.py`)
10. Write system prompt for Groq LLM:
    - Define agent role (home service contractor assistant handling online review prospects)
    - Specify interaction style (professional, friendly, action-oriented)
    - Include context about the three main intents: request_review, punt, dismiss
    - Guide LLM on when to ask for clarification vs. making assumptions
    - Include guidelines for tone and brevity (voice agent responses)
11. Implement main orchestration function `process_user_input(audio_bytes) -> dict`:
    - Call transcribe_audio() → get user text
    - Call classify_and_fill() → extract intent + slots
    - Call appropriate tool -> tool call result (will just be text for response to user for now)
    - Call synthesize_speech() -> audio bytes to play back to user
    - return user transcript, response text, and response audio bytes
12. Implement intent handlers (stubs for now, detailed logic TBD):
    - `handle_next_customer_review_case(customer_id) -> str`, customer_id still needed for sake of iterating through online review prospects
    - `handle_request_review(customer_id) -> str`
    - `handle_review_punt(customer_id) -> str`
    - `handle_review_dismiss(customer_id) -> str`
13. Implement fallback handler for unrecognized intents

### Phase 4: Backend HTTP Interface (`server.py`)
14. Create `/post_audio` POST route (reuse Day4 pattern):
    - Accept multipart file upload (wav file created by JS)
    - Call `process_user_input(audio_bytes)` → get response audio + transcript
    - Return base64-encoded audio (`Audio` tag with data URL scheme) for auto-play + transcript (`P` tag for user transcript and `P` tag for agent response) in response
15. Add `/` GET route serving UI
    - Return FastHTML fast_tag components

### Phase 5: Frontend (FastHTML fast_tag components + `assets/script.js`)
16. Build UI using FastHTML fast_tag components in server.py `/` route:
    - Form `Form` with hidden file input `Input` (HTMX attributes `hx-post="/post_audio"` and `hx-encoding="multipart/form-data"` on form)
    - Hidden audio player `Audio` tag (would be overwritten using out of band swaps from `/post_audio` route)
    - Start button using `Button` tag (makes VAD start listening)
    - Stop button using `Button` tag (makes VAD stop listening, can discard newly halted recording if applicable)
    - Status display areas for transcript + responses (would be overwritten using out of band swaps from `/post_audio` route)
17. Create `assets/script.js` for audio processing (reuse Day4's VAD logic):
    - VAD Web + ONNX setup for auto-detect speech
    - MediaRecorder for audio capture
    - float32ToWav() for WAV encoding
    - Auto-submit form on speech end

### Phase 6: Testing & Refinement
18. Manual testing with sample audio inputs
19. Verify Groq API calls work (credentials, rate limits)
20. Test all intent paths
21. Validate tool calling in strict mode returns expected schema
22. Test error handling (malformed audio, API timeouts, unrecognized speech)

---

## Relevant Files

- [../Day4/index.html](../Day4/index.html) — UI pattern to reference (structure, HTMX attributes)
- [../Day4/script.js](../Day4/script.js) — Audio capture + VAD logic to adapt
- [../Day4/server.py](../Day4/server.py) — HTTP route pattern (/post_audio, response audio)
- [../Day3/intent_classifier.py](../Day3/intent_classifier.py) — Tool calling schema pattern
- [../Day7/server.py](../Day7/server.py) — Static file hosting pattern (reference for serving assets without index.html)

---

## Verification

1. **STT**: Send audio clip, verify transcript matches spoken content
2. **Intent Classification**: Verify LLM returns correct tool call (e.g., `schedule_appointment` for "book me an appointment")
3. **Slot Filling**: Verify extracted slots are populated correctly (e.g., `name: "John"`, `date: "tomorrow"`)
4. **TTS**: Verify response audio plays with correct agent response text
5. **End-to-End**: Record user input → transcribe → classify → respond with audio
6. **Error Handling**: Test with empty audio, malformed input, API failures

---

## Decisions

- **Audio Input**: VAD auto-detection (Day4 pattern) — no manual buttons
- **Backend Architecture**: Simple FastHTML with HTTP GET route and POST route
- **Static Files**: Serve from `Day9/assets/` without index.html file
- **Frontend Implementation**: FastHTML fast_tag components (server-side generated) + client-side JS for audio processing
- **LLM Tool Calling**: Groq's strict mode for reliable intent classification and slot filling
- **TTS Voice**: Orpheus model (Day3/4 proven); voice selection TBD based on testing
- **Intent Schema**: Home contractor use cases (call back, punt, dismiss) — detailed handlers TBD
- **Slot Details**: Deferred pending intent finalization

---

## Further Considerations

1. **Intent & Slot Specification**
    - Which intents should the agent support? (currently assumed: request_review, punt, dismiss)
    - What slots are required for each intent? (e.g., schedule needs name + date + time + service_type)
    - Should the agent confirm extracted slots before executing handlers?

2. **Handler Implementation**
    - Are intent handlers just for generating response text, or should they integrate with external systems (e.g., database, calendar API)?
    - For now, handlers will be stubs that generate appropriate responses; real business logic TBD.

3. **UI/UX Enhancements (Optional for later)**
    - Show extracted intent + slots in UI for user review?
    - Add confirmation prompts before executing critical actions?
    - Add conversation history/transcript?
