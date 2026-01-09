# ADK Streaming WebSocket + Widgets - Comprehensive Technical Architecture

**Project:** adk_streaming_ws_widget_baseline  
**Version:** 1.0  
**Date:** January 8, 2026  
**Status:** Production Ready

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Layers](#architecture-layers)
3. [Application Lifecycle](#application-lifecycle)
4. [Data Flow](#data-flow)
5. [Component Details](#component-details)
6. [WebSocket Protocol](#websocket-protocol)
7. [Widget System](#widget-system)
8. [Logging & Monitoring](#logging--monitoring)
9. [Deployment](#deployment)

---

## System Overview

### Purpose
Multi-modal AI streaming application that provides real-time audio/text interaction with:
- **Bidirectional WebSocket streaming** for low-latency communication
- **Google ADK integration** for advanced language model capabilities
- **Dynamic widget generation** for market data visualization
- **Real-time transcription** for audio modality support

### Key Features
✅ TEXT modality - Instant text-based queries and responses  
✅ AUDIO modality - Real-time voice capture and audio playback  
✅ Widget generation - Auto-generate kpi_cards, tables, timeseries_charts  
✅ Market intelligence - Google Search integration for real-time financial data  
✅ Session persistence - Per-user session management  
✅ Comprehensive logging - INFO-level visibility across all layers  

### Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Backend** | FastAPI | ≥0.110 |
| **WebSocket** | Uvicorn | ≥0.27 |
| **LLM** | Google ADK + Gemini | 1.21.0 + 2.5-flash |
| **Frontend** | HTML5 + ES6 JavaScript | - |
| **Audio** | Web Audio API + AudioWorklet | - |
| **Data Format** | JSON, YAML, Base64 | - |

---

## Architecture Layers

### 1. Presentation Layer (Frontend)

**Location:** `static/`

#### Components:
- **index.html** - Main UI container
  - Message display area with turn-based threading
  - Transcript display (AUDIO modality)
  - Widget output section
  - Connection status indicators
  - Modality selector (TEXT/AUDIO)
  
- **app.js** - Core client logic
  - WebSocket connection & message handling
  - Modality switching
  - Audio device management
  - Turn synchronization
  
- **audio-recorder.js** - Mic capture
  - PCM recording at 16kHz mono
  - Real-time audio streaming to server
  
- **audio-player.js** - Audio playback
  - PCM decoding for 24kHz playback
  - Web Audio API context management
  
- **pcm-recorder-processor.js** - AudioWorklet processor
  - Real-time PCM sample collection
  - 16-bit mono encoding
  
- **pcm-player-processor.js** - AudioWorklet processor
  - Real-time PCM sample playback
  - 24-bit audio output handling

#### UI Sections:
```
┌─────────────────────────────────────────────────┐
│         Header (Title + Status)                  │
├─────────────────────────────────────────────────┤
│ Controls (Modality, Audio buttons, Status)       │
├──────────────────────────┬──────────────────────┤
│  Main Panel              │  Side Panel           │
│  ┌────────────────────┐  │  ┌────────────────┐  │
│  │ Messages Container │  │  │ Connection     │  │
│  │ (user + agent)     │  │  │ Status         │  │
│  └────────────────────┘  │  ├────────────────┤  │
│  ┌────────────────────┐  │  │ Transcript     │  │
│  │ Input + Send Btn   │  │  │ (AUDIO only)   │  │
│  └────────────────────┘  │  ├────────────────┤  │
│                          │  │ Widget Output  │  │
│                          │  │ (JSON display) │  │
│                          │  └────────────────┘  │
└──────────────────────────┴──────────────────────┘
```

---

### 2. Communication Layer (WebSocket)

**Location:** `app/main.py` (lines 196-356)

#### WebSocket Endpoint
- **URL:** `ws://localhost:8090/ws/{user_id}?response_modality=AUDIO|TEXT`
- **Protocol:** JSON message-based
- **Keepalive:** 25-second ping intervals

#### Message Types

**Client → Server:**
```json
{
  "mime_type": "text/plain",
  "data": "What is Apple's stock price?"
}
```

```json
{
  "mime_type": "audio/pcm",
  "data": "<base64-encoded PCM data>"
}
```

**Server → Client:**

1. **turn_start** - New turn initialization
```json
{
  "type": "turn_start",
  "turn_id": "<uuid>",
  "input_modality": "TEXT|AUDIO"
}
```

2. **llm_chunk_audio** - Audio streaming (AUDIO modality only)
```json
{
  "type": "llm_chunk_audio",
  "turn_id": "<uuid>",
  "data": "<base64 audio>",
  "partial": true
}
```

3. **llm_chunk_transcript** - Transcription (AUDIO modality)
```json
{
  "type": "llm_chunk_transcript",
  "turn_id": "<uuid>",
  "delta": "incremental text...",
  "partial": true
}
```

4. **llm_chunk_text** - Text streaming (TEXT modality)
```json
{
  "type": "llm_chunk_text",
  "turn_id": "<uuid>",
  "delta": "incremental text...",
  "partial": true
}
```

5. **ui_widget** - Widget payload (sent only once per turn, at completion)
```json
{
  "type": "ui_widget",
  "turn_id": "<uuid>",
  "widget_type": "kpi_cards",
  "payload": {
    "widget_type": "kpi_cards",
    "payload": {
      "title": "Apple Stock",
      "kpis": [
        {"label": "Price", "value": "$192.50", "delta": "+2.3%"}
      ]
    }
  }
}
```

6. **turn_complete** - Turn finalization
```json
{
  "type": "turn_complete",
  "turn_id": "<uuid>",
  "input_modality": "TEXT|AUDIO",
  "has_widget": true
}
```

7. **keepalive** - Periodic ping
```json
{
  "type": "keepalive",
  "timestamp": "<unix timestamp>"
}
```

---

### 3. Application Layer (Backend)

**Location:** `app/main.py`

#### FastAPI Application Structure

```python
FastAPI()
├── Static Files Middleware
│   └── /static/* → static/ directory
├── Routes
│   ├── GET / → index.html
│   └── WebSocket /ws/{user_id}
│       ├── Connection Setup
│       ├── Session Initialization
│       └── Message Routing
└── Logging Configuration
    ├── Level: INFO
    ├── Format: timestamp - name - level - [function] - message
    └── Handler: StreamHandler (console output)
```

#### Key Functions

**start_agent_session(user_id, response_modality)**
- Retrieves or creates session
- Initializes RunConfig with modality
- Creates LiveRequestQueue
- Starts runner.run_live()
- Returns: (live_events, live_request_queue)

**agent_to_client_messaging(websocket, live_events, response_modality, turn_state)**
- Async loop iterating over live_events
- Merges state deltas for UI state tracking
- Extracts and routes different chunk types
- Applies modality filtering (audio suppression for TEXT mode)
- Sends ui_widget message when turn_complete
- Role: **Agent → Client streaming**

**client_to_agent_messaging(websocket, live_request_queue, turn_state)**
- Async loop receiving client messages
- Validates JSON and message structure
- Manages turn_id synchronization
- Converts mime_type to appropriate content:
  - text/plain → Content(role="user", parts=[Part.from_text()])
  - audio/pcm → LiveRequest(realtime=Blob(mime_type="audio/pcm"))
- Role: **Client → Agent streaming**

**send_keepalive(websocket, interval=25.0)**
- Periodic task sending keepalive pings
- Prevents WebSocket timeout during idle periods
- Catches and logs send failures

---

### 4. AI Agent Layer

**Location:** `google_search_agent/agent.py`

#### LLM Agent Configuration

```python
root_agent = LlmAgent(
    name="root_agent",
    model="gemini-2.5-flash-native-audio-preview-12-2025",
    description="Market data AI with widget routing",
    instruction=ROOT_INSTRUCTIONS,
    tools=[
        google_search,
        market_summary_tool,
        stock_details_tool,
        market_news_tool,
        route_widget_tool,
        extract_fields_tool,
        build_widget_tool,
    ],
    after_tool_callback=after_tool_callback,
)
```

#### Agent Instructions (ROOT_INSTRUCTIONS)
- **Core directive:** ONE-LINER responses
- **Workflow:** google_search → route_widget → extract_fields → build_widget
- **Widget trigger:** Include context keywords (price, stock, vs, trend, etc.)
- **Output:** Pure text responses (no JSON leaks)

#### Available Tools

| Tool | Purpose | Input | Output |
|------|---------|-------|--------|
| `google_search` | Real-time web search | query string | search results |
| `market_summary_tool` | Major indices data | - | market summary |
| `stock_details_tool` | Stock information | symbol | stock metrics |
| `market_news_tool` | Financial headlines | - | news headlines |
| `route_widget_tool` | Widget type selection | answer_synopsis | {mode, widget_type} |
| `extract_fields_tool` | Field extraction | widget_type, answer_text | extracted fields |
| `build_widget_tool` | Widget JSON generation | widget_type, extracted_fields | widget payload |

---

### 5. UI State Management Layer

**Location:** `agent/ui_state_callbacks.py`

#### After-Tool Callback
```python
after_tool_callback(tool, args, tool_context, tool_response)
```

Captures UI state after each tool execution:

**route_widget** execution:
- Sets `ui["mode"]` ← "WIDGET" or "MARKDOWN"
- If WIDGET: Sets `ui["widget_type"]`

**extract_widget_fields** execution:
- Stores `ui["extracted_fields"]` ← extracted field dict

**build_widget** execution:
- Stores `ui["widget_payload"]` ← final widget JSON
- Structure: `{widget_type, payload}`

**State Flow:**
```
tool_response → after_tool_callback → tool_context.state["ui"]
                                          ↓
                            Merged into event.state_delta
                                          ↓
                      app/main.py _merge_state_delta()
                                          ↓
                              ui_state = state.get("ui")
                                          ↓
                            widget_payload extraction
                                          ↓
                            Sent via ui_widget message
```

---

### 6. Widget System Layer

**Location:** `ui/`

#### Widget Registry (`ui/widgets.yaml`)

```yaml
widgets:
  kpi_cards:
    description: Key metrics with deltas
    trigger_keywords: [price, stock, market, change, ...]
    template:
      widget_type: kpi_cards
      payload:
        title: "{{title}}"
        kpis: "{{kpis}}"
  
  table:
    description: Tabular comparison
    trigger_keywords: [compare, comparison, vs, ...]
    template:
      widget_type: table
      payload:
        title: "{{title}}"
        columns: "{{columns}}"
        rows: "{{rows}}"
  
  timeseries_chart:
    description: Time series visualization
    trigger_keywords: [trend, over time, history, ...]
    template:
      widget_type: timeseries_chart
      payload:
        title: "{{title}}"
        series: "{{series}}"
```

#### Widget Router (`ui/widget_router.py`)

**route_widget(answer_synopsis, widget_registry_path)**

Keyword-matching algorithm:
1. Convert answer synopsis to lowercase
2. For each widget type:
   - Count matching trigger keywords
3. Select widget with highest match score
4. Return: `{mode: "WIDGET"|"MARKDOWN", widget_type}`

**Example:**
```
Input: "AAPL: $192.50 (+2.3% stock price today)"
Keyword matches:
  - kpi_cards: "price"(+1) + "stock"(+1) = 2 ← WINNER
  - table: 0
  - timeseries_chart: 0
Output: {mode: "WIDGET", widget_type: "kpi_cards"}
```

#### Field Extractor (`ui/field_extractor.py`)

**extract_widget_fields(widget_type, answer_text, widget_registry_path)**

Extracts structured data from response text:

- **kpi_cards extraction:**
  - Regex pattern: `label = value (delta)`
  - Output: `{title, kpis: [{label, value, delta}]}`

- **table extraction:**
  - Markdown tables: parse `|` delimited rows
  - Fallback: key=value pairs → 2-column table
  - Output: `{title, columns, rows}`

- **timeseries extraction:**
  - Regex pattern: `YYYY or YYYY-MM = numeric_value`
  - Output: `{title, series: [{t: date, v: value}]}`

#### Widget Builder (`ui/widget_builder.py`)

**build_widget(widget_type, extracted_fields, widget_registry_path)**

Mustache-style templating:
1. Load template from registry
2. Replace `{{key}}` with values from extracted_fields
3. Return: `{widget_type, payload}`

**Template Example:**
```yaml
template:
  widget_type: "kpi_cards"
  payload:
    title: "{{title}}"
    kpis: "{{kpis}}"

# Input: {title: "Apple", kpis: [{label: "Price", value: "$192.50", delta: "+2.3%"}]}

# Output:
{
  widget_type: "kpi_cards",
  payload: {
    title: "Apple",
    kpis: [{label: "Price", value: "$192.50", delta: "+2.3%"}]
  }
}
```

---

## Application Lifecycle

### 1. Startup Phase

```
┌─────────────────────────────────────────────────┐
│ python -m uvicorn app.main:app --port 8090      │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Logging Configuration (INFO level)              │
│ - basicConfig with StreamHandler                │
│ - Root logger set to INFO level                 │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Initialize Session Service                      │
│ InMemorySessionService() - in-memory state      │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Initialize Runner                               │
│ - Wraps root_agent                              │
│ - Registers session_service                     │
│ - Loads all tools                               │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Mount Static Files (index.html, js, css)        │
│ Register WebSocket endpoint /ws/{user_id}       │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Server Ready - Listening on 0.0.0.0:8090        │
└─────────────────────────────────────────────────┘
```

**Logs at Startup:**
```
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - ================================================================================
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - APPLICATION STARTUP
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Timestamp: 2026-01-08T10:00:00.000000
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - App Name: adk-streaming-ws-widget
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - ================================================================================
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Static directory: ...
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Initializing InMemorySessionService...
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - InMemorySessionService initialized
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Initializing Runner with agent: root_agent, model: ...
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Runner initialized successfully with 7 tools
```

---

### 2. Connection Phase

```
┌─────────────────────────────────────────────────┐
│ Browser: Connect to ws://localhost:8090/ws/123  │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ websocket_endpoint(websocket, user_id=123, response_modality="TEXT")
│ - Accept connection
│ - Initialize turn_state = {turn_id: None, input_modality: None}
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ start_agent_session(user_id="123", response_modality="TEXT")
│ - Retrieve or create session
│ - Create RunConfig(streaming_mode=BIDI, response_modalities=["TEXT"])
│ - Initialize LiveRequestQueue
│ - Start runner.run_live()
│ - Returns: (live_events, live_request_queue)
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Send server_ready message to client             │
│ {type: "server_ready", user_id, response_modality, protocol}
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Launch 3 concurrent async tasks:                │
│ 1. agent_to_client_messaging (streaming out)    │
│ 2. client_to_agent_messaging (receiving in)     │
│ 3. send_keepalive (25s heartbeat)               │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ ✓ Connection Ready - Awaiting user input        │
└─────────────────────────────────────────────────┘
```

**Logs at Connection:**
```
2026-01-08 10:00:05 - __main__ - INFO - [websocket_endpoint] - ================================================================================
2026-01-08 10:00:05 - __main__ - INFO - [websocket_endpoint] - WebSocket connected: user_id=123, response_modality=TEXT
2026-01-08 10:00:05 - __main__ - INFO - [websocket_endpoint] - ================================================================================
2026-01-08 10:00:05 - __main__ - INFO - [start_agent_session] - Starting agent session - user_id: 123, response_modality: TEXT
2026-01-08 10:00:06 - __main__ - INFO - [start_agent_session] - Agent session started successfully
2026-01-08 10:00:06 - __main__ - INFO - [websocket_endpoint] - Sending server_ready message to client
2026-01-08 10:00:06 - __main__ - INFO - [websocket_endpoint] - Launching messaging tasks - agent_to_client, client_to_agent, keepalive
```

---

### 3. Query Processing Phase

```
User Query: "What is Apple's stock price?"
                       ↓
┌─────────────────────────────────────────────────┐
│ CLIENT SIDE: app.js receives input              │
│ - Build JSON: {mime_type: "text/plain", data: "..."}
│ - Send via WebSocket
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ SERVER: client_to_agent_messaging()             │
│ - Parse JSON message
│ - Initialize turn_state if new:
│   - turn_id = "uuid-xxx"
│   - input_modality = "TEXT"
│ - Send turn_start message to client
│ - Convert to Content(role="user", parts=[Part.from_text()])
│ - Queue in live_request_queue
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ ADK RUNNER: Processes request through agent     │
│ - Calls agent.process_input(content)
│ - Agent decides to call google_search tool
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ GOOGLE SEARCH: Retrieves real-time data         │
│ - Fetches current AAPL price
│ - Returns: "AAPL: $192.50, +2.3%, up..."
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ AGENT: Generates response with keywords         │
│ - Formulates one-liner: "AAPL: $192.50 (+2.3% stock price today)"
│ - Includes trigger keyword "stock price"
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ AGENT: Calls route_widget tool                  │
│ - Input: answer_synopsis = "AAPL: $192.50 (+2.3% stock price today)"
│ - Keyword matching finds: "price"(+1) + "stock"(+1) = 2
│ - Routes to: kpi_cards widget
│ - After-callback: ui["mode"] = "WIDGET", ui["widget_type"] = "kpi_cards"
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ AGENT: Calls extract_widget_fields tool         │
│ - Input: widget_type="kpi_cards", answer_text="full response"
│ - Extracts: {title: "Apple Stock", kpis: [{label: "Price", ...}]}
│ - After-callback: ui["extracted_fields"] = extracted data
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ AGENT: Calls build_widget tool                  │
│ - Input: widget_type="kpi_cards", extracted_fields={...}
│ - Template: {widget_type, payload: {title, kpis: "{{kpis}}"}}
│ - Renders: {widget_type: "kpi_cards", payload: {title, kpis: [...]}}
│ - After-callback: ui["widget_payload"] = widget JSON
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ ADK RUNNER: Streams response text chunks        │
│ - Emits llm_chunk_text events
│ - Each event includes state_delta with ui updates
└─────────────────────────────────────────────────┘
```

---

### 4. Response Streaming Phase

```
┌─────────────────────────────────────────────────┐
│ SERVER: agent_to_client_messaging()             │
│ Async loop receiving live_events from runner    │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ For each event:                                 │
│ 1. Merge state_delta into session state         │
│ 2. Extract widget_payload from ui state         │
│ 3. Filter and route by modality:                │
│    - AUDIO modality: send audio chunks          │
│    - TEXT modality: suppress audio chunks ✓     │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Send streaming chunks to client                 │
│ {type: "llm_chunk_text", delta: "...", partial: true}
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ CLIENT: app.js receives chunks                  │
│ - Accumulate in currentTranscript
│ - Display in transcript element
│ - Add to messages container
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Continue until turn_complete event              │
└─────────────────────────────────────────────────┘
```

---

### 5. Widget Delivery Phase

```
┌─────────────────────────────────────────────────┐
│ When event.turn_complete = true:                │
│ - widget_payload extracted from merged state    │
│ - Both set by after_tool_callbacks              │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ IF widget_payload exists:                       │
│ - Send ui_widget message:                       │
│   {                                             │
│     type: "ui_widget",                          │
│     turn_id: "uuid-xxx",                        │
│     widget_type: "kpi_cards",                   │
│     payload: {                                  │
│       widget_type: "kpi_cards",                 │
│       payload: {                                │
│         title: "Apple Stock",                   │
│         kpis: [{label: "Price", value: "$192.50", delta: "+2.3%"}]
│       }                                         │
│     }                                           │
│   }                                             │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ CLIENT: app.js receives ui_widget               │
│ - Parse message                                 │
│ - Store currentWidget = msg.payload             │
│ - Build display object:                         │
│   {widget_type: msg.widget_type, payload: msg.payload}
│ - Display as formatted JSON in widgetOutput     │
│ - Log to console for debugging                  │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ Send turn_complete message                      │
│ {type: "turn_complete", turn_id, has_widget: true}
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┘
│ CLIENT: UI updates                              │
│ - Reset for next turn                           │
│ - Focus input field                             │
│ - Display: "✓ Turn complete"                    │
└─────────────────────────────────────────────────┘
```

---

### 6. Turn Reset Phase

```
┌─────────────────────────────────────────────────┐
│ After turn_complete sent:                       │
│ - turn_state["turn_id"] = None                  │
│ - turn_state["input_modality"] = None           │
│ - ui_state reset to empty dict                  │
│ - Ready for next query                          │
└─────────────────────────────────────────────────┘
```

---

### 7. Disconnect Phase

```
WebSocket Disconnect (client closes or error)
                       ↓
┌─────────────────────────────────────────────────┐
│ except WebSocketDisconnect:                     │
│ - Log disconnect                                │
└─────────────────────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────┐
│ finally block: Cleanup                          │
│ - Close live_request_queue                      │
│ - Cancel all async tasks:                       │
│   - agent_to_client_task                        │
│   - client_to_agent_task                        │
│   - keepalive_task                              │
│ - Log cleanup complete                          │
└─────────────────────────────────────────────────┘
```

**Logs at Disconnect:**
```
2026-01-08 10:02:15 - __main__ - INFO - [websocket_endpoint] - WebSocket disconnected: user_id=123
2026-01-08 10:02:15 - __main__ - INFO - [websocket_endpoint] - Cleaning up WebSocket: user_id=123
2026-01-08 10:02:15 - __main__ - INFO - [websocket_endpoint] - WebSocket cleanup complete: user_id=123
2026-01-08 10:02:15 - __main__ - INFO - [websocket_endpoint] - ================================================================================
```

---

## Data Flow

### Complete Message Flow Diagram

```
CLIENT                          SERVER                        AGENT
  │                               │                              │
  │──────── Browser Open ──────────→  Accept WS Connection      
  │                               │                              
  │                               │──────── Initialize ────────→ 
  │                               │                          LlmAgent
  │←─── server_ready ─────────────│←──── Session Created ────── 
  │                               │                              
  │                               │  ╔═══════════════════════╗  
  │                               │  ║  Concurrent Tasks     ║  
  │                               │  ║  - agent_to_client    ║  
  │                               │  ║  - client_to_agent    ║  
  │                               │  ║  - keepalive          ║  
  │                               │  ╚═══════════════════════╝  
  │                               │                              
  │─── turn_start ─────────────→  │ (if new input)               
  │ (with turn_id)              │                              
  │                               │                              
  │──── user message ──────────────→ client_to_agent_messaging   
  │  {mime_type, data}          │           │                  
  │                               │           ↓                  
  │                               │         Content              
  │                               │           │                  
  │                               │           ↓─ queue ────────→ 
  │                               │                      Runner  
  │                               │                        │     
  │                               │                        ↓     
  │                               │                    process() 
  │                               │                        │     
  │                               │                        ↓─ tool: google_search
  │                               │                        ↓─ tool: route_widget
  │                               │      ←─ event stream ──     
  │                               │            │                 
  │                               │            ↓                 
  │◄────── llm_chunk_text ────────┤ agent_to_client_messaging   
  │      (partial chunks)        │      (merge state)           
  │                               │            │                 
  │                               │            ↓                 
  │                               │      Extract widget_payload  
  │                               │      from state              
  │                               │            │                 
  │                               │     [turn_complete check]    
  │                               │            │                 
  │◄───── ui_widget ──────────────┤   {type, widget_type,       
  │    (payload JSON)            │    payload}                  
  │                               │            │                 
  │◄──── turn_complete ───────────┤   {type, turn_id,           
  │  (marks end of turn)         │    has_widget}              
  │                               │            │                 
  │ [Process widget in JS]       │     [Reset state]            
  │ Display in widgetOutput       │            │                 
  │                               │            ↓                 
  │                               │     Ready for next turn     
  │                               │                              
  │──── (next query) ────────────→                              
  │                               │                              
  ◇────────────────────────────────◇────────────────────────────◇
```

### State Propagation Flow

```
LLM Agent Execution
        │
        ├─ tool_name = "route_widget"
        │   └─ after_tool_callback()
        │       └─ tool_context.state["ui"]["mode"] ← response.mode
        │       └─ tool_context.state["ui"]["widget_type"] ← response.widget_type
        │
        ├─ tool_name = "extract_widget_fields"
        │   └─ after_tool_callback()
        │       └─ tool_context.state["ui"]["extracted_fields"] ← response
        │
        └─ tool_name = "build_widget"
            └─ after_tool_callback()
                └─ tool_context.state["ui"]["widget_payload"] ← response
                    └─ {widget_type: "...", payload: {...}}
                    
                    │
                    ↓ (in event.state_delta)
                    
            Event Stream (live_events)
                    │
                    ↓ in agent_to_client_messaging()
                    
            _merge_state_delta(state, event.state_delta)
                    │
                    ↓
                    
            state["ui"]["widget_payload"]
                    │
                    ├─ Extract widget_type
                    ├─ Extract payload
                    │
                    ↓ (when turn_complete)
                    
            ui_widget message
            {
              type: "ui_widget",
              turn_id: "...",
              widget_type: "kpi_cards",
              payload: {...}
            }
                    │
                    ↓
                    
            WebSocket.send_text(JSON)
                    │
                    ↓
                    
            Client: websocket.onmessage()
                    │
                    ├─ Parse JSON
                    ├─ Verify turn_id matches
                    ├─ Store currentWidget
                    ├─ Build display object
                    │
                    ↓
                    
            widgetOutput.textContent = JSON.stringify(display, null, 2)
```

---

## Component Details

### Backend Components

#### app/main.py (388 lines)
- **Responsibility:** FastAPI application, WebSocket handling, message routing
- **Key Functions:**
  - `websocket_endpoint()` - Connection lifecycle
  - `start_agent_session()` - Session initialization
  - `agent_to_client_messaging()` - Response streaming
  - `client_to_agent_messaging()` - Request receiving
  - `send_keepalive()` - Periodic pings
  
#### google_search_agent/agent.py (160 lines)
- **Responsibility:** LLM agent configuration and tool binding
- **Key Elements:**
  - `root_agent` - LlmAgent instance
  - `ROOT_INSTRUCTIONS` - Agent behavior directives
  - Tool wrappers (route_widget, extract_fields, build_widget)
  - Market data tools (summary, stock_details, news)

#### agent/ui_state_callbacks.py (35 lines)
- **Responsibility:** Capture UI state after tool execution
- **Key Function:**
  - `after_tool_callback()` - Tool completion handler

#### ui/widget_router.py (30 lines)
- **Responsibility:** Keyword-based widget type selection
- **Key Function:**
  - `route_widget()` - Score matching and widget selection

#### ui/field_extractor.py (85 lines)
- **Responsibility:** Structured data extraction from text
- **Key Functions:**
  - `_extract_kpis()` - Extract key-value metrics
  - `_extract_table()` - Extract tabular data
  - `_extract_timeseries()` - Extract temporal data
  - `extract_widget_fields()` - Main extraction dispatcher

#### ui/widget_builder.py (35 lines)
- **Responsibility:** Template rendering and widget generation
- **Key Functions:**
  - `_render_template()` - Mustache-style substitution
  - `build_widget()` - Final widget JSON generation

### Frontend Components

#### static/index.html (194 lines)
- **Structure:** Header, Controls, Content (Main + Side panels)
- **Elements:**
  - Modality selector buttons (TEXT/AUDIO)
  - Audio control buttons (Start/Stop)
  - Status indicators
  - Message container
  - Input field with Send button
  - Transcript display (side panel)
  - Widget output display (side panel)

#### static/js/app.js (344 lines)
- **Responsibility:** Client-side application logic
- **Key Functions:**
  - `connectWebSocket()` - WebSocket initialization
  - `websocket.onmessage()` - Message routing
  - `sendMessage()` - Message transmission
  - `startAudio()` / `stopAudio()` - Audio control
  - `sendTextMessage()` - Text message handling

#### static/js/audio-recorder.js
- **Responsibility:** Microphone capture and streaming
- **Dependencies:** Web Audio API, AudioWorklet

#### static/js/audio-player.js
- **Responsibility:** Audio playback and rendering
- **Dependencies:** Web Audio API, AudioWorklet

#### static/js/pcm-recorder-processor.js
- **Responsibility:** AudioWorklet processor for recording
- **Functionality:** Real-time PCM sample collection at 16kHz

#### static/js/pcm-player-processor.js
- **Responsibility:** AudioWorklet processor for playback
- **Functionality:** Real-time PCM sample output at 24kHz

---

## WebSocket Protocol

### Message Structure

All messages are JSON-encoded text frames.

### Client Message Format

```json
{
  "mime_type": "text/plain" | "audio/pcm",
  "data": "<string>" | "<base64>"
}
```

### Server Message Format

```json
{
  "type": "<message_type>",
  "turn_id": "<uuid>",
  ... additional fields based on type ...
}
```

### Message Type Reference

| Type | Sender | Trigger | Payload | Notes |
|------|--------|---------|---------|-------|
| `server_ready` | Server | Connection accepted | user_id, response_modality, protocol | Handshake |
| `turn_start` | Server | New input received | turn_id, input_modality | Begins turn |
| `llm_chunk_audio` | Server | Response streaming | turn_id, data, partial | Audio only |
| `llm_chunk_transcript` | Server | Response streaming | turn_id, delta, partial | Audio mode |
| `llm_chunk_text` | Server | Response streaming | turn_id, delta, partial | TEXT mode |
| `ui_widget` | Server | Turn complete + widget | turn_id, widget_type, payload | JSON payload |
| `turn_complete` | Server | Turn finished | turn_id, input_modality, has_widget | Turn end marker |
| `keepalive` | Server | Timer (25s) | timestamp | Idle connection preservation |
| `error` | Server | Error condition | message | Error message |

### Error Handling

**Client → Server Errors:**
- Invalid JSON: Logged and skipped
- Unsupported mime_type: Logged warning, not sent
- Disconnection: Graceful cleanup

**Server → Client Errors:**
- Session startup failure: Close with code 1008
- Message send failure: Logged, continue
- Widget generation failure: Logged, continue to next turn

---

## Widget System

### Widget Types

#### 1. kpi_cards
- **Use Case:** Individual metrics with deltas
- **Trigger Keywords:** price, stock, market, change, performance, quote
- **Fields:**
  - `title`: String - Widget title
  - `kpis`: Array - List of KPI objects
    - `label`: String - Metric name
    - `value`: String - Metric value
    - `delta`: String - Change indicator

**Example:**
```json
{
  "widget_type": "kpi_cards",
  "payload": {
    "title": "Apple Stock",
    "kpis": [
      {"label": "Price", "value": "$192.50", "delta": "+2.3%"},
      {"label": "Market Cap", "value": "$3.2T", "delta": "+1.5%"},
      {"label": "Volume", "value": "45.2M", "delta": "-10%"}
    ]
  }
}
```

#### 2. table
- **Use Case:** Comparative data in rows/columns
- **Trigger Keywords:** compare, comparison, vs, versus, competitors, rankings
- **Fields:**
  - `title`: String - Widget title
  - `columns`: Array<String> - Column headers
  - `rows`: Array<Array<String>> - Data rows

**Example:**
```json
{
  "widget_type": "table",
  "payload": {
    "title": "AAPL vs MSFT",
    "columns": ["Metric", "AAPL", "MSFT"],
    "rows": [
      ["Price", "$192.50", "$420.30"],
      ["Change", "+2.3%", "+1.8%"],
      ["Volume", "45.2M", "32.1M"]
    ]
  }
}
```

#### 3. timeseries_chart
- **Use Case:** Temporal trends and movements
- **Trigger Keywords:** trend, over time, history, historical, movement, gains, decline, momentum
- **Fields:**
  - `title`: String - Widget title
  - `series`: Array - Data points
    - `t`: String - Timestamp (YYYY or YYYY-MM)
    - `v`: Number - Value

**Example:**
```json
{
  "widget_type": "timeseries_chart",
  "payload": {
    "title": "TSLA 30-Day Trend",
    "series": [
      {"t": "2025-12-09", "v": 325.10},
      {"t": "2025-12-10", "v": 322.50},
      {"t": "2025-12-11", "v": 318.75},
      {"t": "2025-12-12", "v": 330.25}
    ]
  }
}
```

### Widget Generation Pipeline

```
User Query
    ↓
Google Search ← Get current data
    ↓
Agent Response ← Generate one-liner with keywords
    ↓
route_widget() ← Score keywords, select type
    ↓
extract_widget_fields() ← Parse response text for data
    ↓
build_widget() ← Render template with extracted fields
    ↓
ui_widget message ← Send to client
    ↓
Client Display ← Render JSON in UI
```

---

## Logging & Monitoring

### Logging Configuration

**Level:** INFO  
**Format:** `%(asctime)s - %(name)s - %(levelname)s - [%(funcName)s] - %(message)s`  
**Output:** Console (StreamHandler)

### Logging Points

#### Startup (app/main.py)
```
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - ================================================================================
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - APPLICATION STARTUP
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Initializing InMemorySessionService...
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - InMemorySessionService initialized
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Initializing Runner with agent: root_agent...
2026-01-08 10:00:00 - __main__ - INFO - [<module>] - Runner initialized successfully with 7 tools
```

#### Connection (app/main.py)
```
2026-01-08 10:00:05 - __main__ - INFO - [websocket_endpoint] - ================================================================================
2026-01-08 10:00:05 - __main__ - INFO - [websocket_endpoint] - WebSocket connected: user_id=123, response_modality=TEXT
2026-01-08 10:00:05 - __main__ - INFO - [start_agent_session] - Starting agent session...
2026-01-08 10:00:06 - __main__ - INFO - [websocket_endpoint] - Sending server_ready message to client
2026-01-08 10:00:06 - __main__ - INFO - [websocket_endpoint] - Launching messaging tasks...
```

#### Query Processing
```
2026-01-08 10:00:10 - __main__ - INFO - [client_to_agent_messaging] - Starting client_to_agent_messaging
2026-01-08 10:00:10 - __main__ - INFO - [client_to_agent_messaging] - Received message - mime_type: text/plain, data_length: 28
2026-01-08 10:00:10 - __main__ - INFO - [client_to_agent_messaging] - New turn started - turn_id: 550e8400-e29b-41d4-a716-446655440000, input_modality: TEXT
2026-01-08 10:00:10 - google_search_agent.agent - INFO - [after_tool_callback] - Tool executed - name: google_search, args: (...)
2026-01-08 10:00:11 - google_search_agent.agent - INFO - [after_tool_callback] - Widget routing - mode: WIDGET, widget_type: kpi_cards
2026-01-08 10:00:11 - google_search_agent.agent - INFO - [after_tool_callback] - Fields extracted - count: 5
2026-01-08 10:00:11 - google_search_agent.agent - INFO - [after_tool_callback] - Widget built - type: kpi_cards
```

#### Response Streaming
```
2026-01-08 10:00:11 - __main__ - INFO - [agent_to_client_messaging] - Starting agent_to_client_messaging - response_modality: TEXT
2026-01-08 10:00:11 - __main__ - INFO - [agent_to_client_messaging] - Event received - type: content_part_delta, partial: true
2026-01-08 10:00:11 - __main__ - INFO - [agent_to_client_messaging] - Sending text chunk - turn_id: 550e8400..., length: 45
2026-01-08 10:00:12 - __main__ - INFO - [agent_to_client_messaging] - Turn complete - turn_id: 550e8400..., has_widget: true
2026-01-08 10:00:12 - __main__ - INFO - [agent_to_client_messaging] - Widget payload structure: {widget_type: kpi_cards, ...}
2026-01-08 10:00:12 - __main__ - INFO - [agent_to_client_messaging] - Sending widget - widget_type: kpi_cards, payload_keys: [title, kpis], turn_id: 550e8400...
2026-01-08 10:00:12 - __main__ - INFO - [agent_to_client_messaging] - Widget sent successfully
2026-01-08 10:00:12 - __main__ - INFO - [agent_to_client_messaging] - Turn complete message sent
```

#### Keepalive
```
2026-01-08 10:00:35 - __main__ - INFO - [send_keepalive] - Sent keepalive ping
```

#### Disconnect
```
2026-01-08 10:02:15 - __main__ - INFO - [websocket_endpoint] - WebSocket disconnected: user_id=123
2026-01-08 10:02:15 - __main__ - INFO - [websocket_endpoint] - Cleaning up WebSocket: user_id=123
2026-01-08 10:02:15 - __main__ - INFO - [websocket_endpoint] - WebSocket cleanup complete: user_id=123
```

### Monitoring Metrics

- **Connection Count:** Active WebSocket connections
- **Messages Per Minute:** Client messages received
- **Widget Generation Rate:** Widgets created per turn
- **Average Response Time:** Time from query to first chunk
- **Widget Success Rate:** Widget payloads sent / total turns
- **Error Rate:** Exceptions logged per session
- **Keepalive Success:** Pings sent vs failed

---

## Deployment

### Prerequisites
- Python 3.12+
- Google API Key (ADK)
- Modern browser (Chrome, Firefox, Safari, Edge)

### Installation

```bash
# Clone repository
cd adk_streaming_ws_widget_baseline

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with GOOGLE_API_KEY and optional ADK_MODEL
```

### Configuration (.env)

```env
GOOGLE_API_KEY=<your-api-key>
ADK_MODEL=gemini-2.5-flash-native-audio-preview-12-2025
```

### Running the Application

```bash
# Development mode (auto-reload)
uvicorn app.main:app --reload --port 8090

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8090 --workers 4

# With Gunicorn (production)
gunicorn -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8090 -w 4 app.main:app
```

### Access
Open browser: `http://localhost:8090`

### System Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 2GB | 4GB+ |
| Network | 1 Mbps | 10 Mbps+ |
| Browser | Modern | Chrome/Firefox latest |
| Latency | <500ms | <100ms |

### Performance Tuning

- **Uvicorn workers:** Match CPU cores
- **Keepalive interval:** Adjust for network conditions (default 25s)
- **Session timeout:** Implement for long-idle connections
- **Rate limiting:** Add per-user/IP limits
- **Connection pooling:** Use for external services

### Docker Deployment

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8090"]
```

```bash
docker build -t adk-streaming-widget .
docker run -p 8090:8090 -e GOOGLE_API_KEY=<key> adk-streaming-widget
```

---

## Troubleshooting

### Common Issues

#### 1. WebSocket 1008 Policy Violation
- **Cause:** Invalid or missing ADK_MODEL
- **Fix:** Verify `ADK_MODEL` in .env is valid (e.g., `gemini-2.5-flash-native-audio-preview-12-2025`)

#### 2. Audio Not Playing
- **Cause:** Browser permissions or AudioWorklet loading
- **Fix:** Check browser console for errors, grant microphone permission

#### 3. Widget Not Displaying
- **Cause:** Missing trigger keywords in agent response
- **Fix:** Agent must include keywords (price, stock, vs, trend, etc.) in answer

#### 4. Transcript Empty
- **Cause:** AUDIO modality not detected properly
- **Fix:** Verify response_modality in WebSocket URL

#### 5. Slow Responses
- **Cause:** Network latency or model processing time
- **Fix:** Check network conditions, consider using faster model

---

## API Reference

### WebSocket Endpoint

```
GET ws://localhost:8090/ws/{user_id}?response_modality=AUDIO|TEXT
```

**Parameters:**
- `user_id` (path) - Unique user identifier
- `response_modality` (query) - AUDIO or TEXT (default: AUDIO)

**Response:**
- `server_ready` message on successful connection

### HTTP Endpoints

```
GET /
```
Returns: index.html

```
GET /static/<path:path>
```
Returns: Static files (JS, CSS, etc.)

---

## Future Enhancements

1. **Session Persistence** - Store sessions in database
2. **User Authentication** - Add OAuth/JWT support
3. **Widget Rendering** - Render kpi_cards as charts, tables as grids
4. **Multi-agent Support** - Allow multiple specialized agents
5. **Rate Limiting** - Implement per-user and IP rate limits
6. **Caching** - Cache frequently asked queries
7. **Analytics** - Track user interactions and query trends
8. **Multi-language Support** - Support queries in multiple languages
9. **Custom Widgets** - Allow users to define custom widget types
10. **Real-time Collaboration** - Multiple users on same session

---

## Appendix: Quick Reference

### Project Structure
```
adk_streaming_ws_widget_baseline/
├── app/
│   ├── __init__.py
│   └── main.py (388 lines)
├── agent/
│   ├── __init__.py
│   └── ui_state_callbacks.py (35 lines)
├── google_search_agent/
│   ├── __init__.py
│   └── agent.py (160 lines)
├── ui/
│   ├── __init__.py
│   ├── field_extractor.py (85 lines)
│   ├── widget_builder.py (35 lines)
│   ├── widget_registry.py
│   ├── widget_router.py (30 lines)
│   └── widgets.yaml
├── static/
│   ├── index.html (194 lines)
│   └── js/
│       ├── app.js (344 lines)
│       ├── audio-recorder.js
│       ├── audio-player.js
│       ├── pcm-recorder-processor.js
│       └── pcm-player-processor.js
├── .env (2 lines)
├── requirements.txt (8 lines)
└── README.md
```

### Key Metrics
- **Total Lines of Code:** ~1,500+
- **Backend Modules:** 6
- **Frontend Scripts:** 5
- **Widget Types:** 3
- **Available Tools:** 7
- **Concurrent Tasks:** 3 per connection
- **Message Types:** 8+
- **Logging Points:** 20+

### Response Times (Typical)
- Connection establishment: <200ms
- First chunk delivery: <1s
- Complete response: 2-5s
- Widget generation: 500ms-1s
- Total turn: 3-6s

---

## Document Metadata

- **Version:** 1.0
- **Last Updated:** January 8, 2026
- **Author:** Architecture Documentation
- **Status:** Current
- **Next Review:** As needed upon feature changes
