# Baseline-based ADK Streaming WebSocket + Widget Payloads

This project uses the ADK docs example as the baseline server (`Runner.run_live()` + `LiveRequestQueue`) and adds:
- Turn synchronization (`turn_id`)
- Separate websocket message types:
  - `turn_start`, `llm_chunk_audio`, `llm_chunk_transcript` (AUDIO) / `llm_chunk_text` (TEXT),
  - `ui_widget`, `turn_complete`
- Custom tools to:
  1) Identify widget type (`route_widget`)
  2) Extract fields (`extract_widget_fields`)
  3) Populate widget JSON (`build_widget`)
- Hard guarantee: widget JSON is never sent via transcript/text streams (prompt + server-side guard).

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# set GOOGLE_API_KEY, optionally ADK_MODEL

uvicorn app.main:app --reload --port 8000
```

Open: http://localhost:8000/

## WebSocket

Client sends baseline-compatible messages:
```json
{"mime_type":"text/plain","data":"Hello"}
{"mime_type":"audio/pcm","data":"<base64 pcm>"}
```

Server emits:
- `turn_start {turn_id}`
- streaming chunks (`llm_chunk_audio`, `llm_chunk_transcript` or `llm_chunk_text`)
- `ui_widget {turn_id, payload}` at turn completion (only JSON channel)
- `turn_complete {turn_id}`
