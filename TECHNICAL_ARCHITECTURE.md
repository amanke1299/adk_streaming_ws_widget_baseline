# Technical Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Browser                              │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           HTML/CSS UI Layer                         │   │
│  │  - Responsive design                                │   │
│  │  - Real-time message display                        │   │
│  │  - Status indicators                                │   │
│  └────────────────┬─────────────────────────────────────┘   │
│                   │                                           │
│  ┌────────────────▼─────────────────────────────────────┐   │
│  │          JavaScript Application (app.js)            │   │
│  │  - WebSocket connection management                  │   │
│  │  - Message routing                                  │   │
│  │  - State management                                 │   │
│  │  - Audio initialization                             │   │
│  └────┬───────────────────────────────────┬─────────────┘   │
│       │                                   │                  │
│  ┌────▼──────────────────────────┐  ┌────▼──────────────┐   │
│  │  Audio Player                 │  │  Audio Recorder   │   │
│  │  (audio-player.js)            │  │  (audio-recorder) │   │
│  └────┬──────────────────────────┘  └────┬──────────────┘   │
│       │                                   │                  │
│  ┌────▼──────────────────────────────────▼──────────────┐   │
│  │       Web Audio API AudioContext                     │   │
│  │       (Sample Rate: 24kHz playback/16kHz record)     │   │
│  └────┬──────────────────────────────────┬──────────────┘   │
│       │                                   │                  │
│  ┌────▼──────────────────────────┐  ┌────▼──────────────┐   │
│  │  PCM Player Processor          │  │  PCM Recorder     │   │
│  │  AudioWorklet                  │  │  AudioWorklet     │   │
│  │  (pcm-player-processor.js)     │  │  (pcm-recorder)   │   │
│  │  - Ring buffer (180s)          │  │  - Float32 capture│   │
│  │  - Underflow handling          │  │  - Mono channel   │   │
│  │  - Interrupt support           │  │  - Auto-send      │   │
│  └────┬──────────────────────────┘  └────┬──────────────┘   │
│       │                                   │                  │
│  ┌────▼────────────────────────────────▼──────────────┐     │
│  │         OS Audio Subsystem                        │     │
│  │  (System speakers ◄──────► Microphone)            │     │
│  └───────────────────────────────────────────────────┘     │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐   │
│  │          WebSocket Connection                       │   │
│  │  ws://localhost:8090/ws/{session_id}               │   │
│  │  ?response_modality={TEXT|AUDIO}                   │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────┬────────────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │   Network   │
                    │  (WebSocket)│
                    └──────┬──────┘
                           │
┌──────────────────────────▼────────────────────────────────────┐
│                    Python Backend Server                      │
├───────────────────────────────────────────────────────────────┤
│  FastAPI Application (app/main.py)                           │
│  ├─ WebSocket endpoint handler                              │
│  ├─ Session management                                      │
│  ├─ Message routing                                         │
│  └─ Audio/Text processing                                   │
│                                                               │
│  ADK Runner & AI Agent                                       │
│  ├─ LLM Agent (Gemini Live 2.5)                             │
│  ├─ Tool management (widget routing, extraction, builder)   │
│  ├─ State callbacks                                         │
│  └─ Response modality handling                              │
└───────────────────────────────────────────────────────────────┘
```

## Data Flow

### TEXT Mode Data Flow
```
User Input
    ↓
JavaScript (app.js)
    ↓
WebSocket: {mime_type: "text/plain", data: "..."}
    ↓
FastAPI endpoint
    ↓
ADK Agent (LLM processing)
    ↓
WebSocket Response: {type: "llm_chunk_text", delta: "...", turn_id: "..."}
    ↓
JavaScript WebSocket handler
    ↓
Update Transcript & Messages UI
```

### AUDIO Mode Data Flow

#### Recording (Client → Server)
```
Microphone (48kHz default)
    ↓
Web Audio API (getUserMedia)
    ↓
PCM Recorder Processor (AudioWorklet)
    ↓
Float32Array chunks (128 samples ≈ 8ms)
    ↓
Convert Float32 → Int16 PCM
    ↓
JavaScript app.js handler
    ↓
Base64 encode
    ↓
WebSocket: {mime_type: "audio/pcm", data: "base64..."}
    ↓
FastAPI endpoint
    ↓
ADK Agent (audio processing)
```

#### Playback (Server → Client)
```
ADK Agent (generates response audio)
    ↓
WebSocket Response: {type: "llm_chunk_audio", data: "base64...", turn_id: "..."}
    ↓
JavaScript WebSocket handler
    ↓
Base64 decode → ArrayBuffer
    ↓
Send to PCM Player via audioPlayerNode.port.postMessage()
    ↓
PCM Player Processor (AudioWorklet)
    ↓
Ring Buffer Management:
    - Write Int16 PCM into ring buffer
    - Handle overflow (circular buffer)
    ↓
process() method called (~128 samples/block)
    ↓
Convert Int16 → Float32 for playback
    ↓
Write to AudioContext destination
    ↓
Web Audio API processing
    ↓
System Speakers
```

## Component Details

### 1. Main Application (app.js)
**Responsibilities:**
- WebSocket lifecycle management
- Message dispatching
- Modality switching
- State management (currentTurn, isRecording, etc.)
- DOM manipulation
- Event handling

**Key Functions:**
- `connectWebSocket()`: Establishes WS connection
- `sendMessage(payload)`: Sends to server
- `startAudio()`: Initializes audio capture/playback
- `stopAudio()`: Stops audio operations
- WebSocket event handlers (onopen, onmessage, onclose, onerror)

### 2. Audio Player (audio-player.js)
**Responsibilities:**
- Set up Web Audio API context
- Load PCM player worklet
- Create AudioWorkletNode
- Connect to output destination

**Configuration:**
- Sample Rate: 24kHz (matches server audio generation)
- Channels: Mono (converted to stereo in processor)
- Buffer: 180 seconds of audio

### 3. Audio Recorder (audio-recorder.js)
**Responsibilities:**
- Request microphone permission
- Set up Web Audio API context
- Load PCM recorder worklet
- Create media stream source
- Connect recorder to worklet

**Configuration:**
- Sample Rate: 16kHz
- Channels: 1 (mono)
- Echo Cancellation: Enabled
- Noise Suppression: Enabled
- Conversion: Float32 → Int16 PCM

### 4. PCM Player Processor (pcm-player-processor.js)
**Type:** AudioWorkletProcessor

**Data Structure:**
```javascript
this.buffer = new Float32Array(bufferSize)  // Ring buffer
this.writeIndex = 0                          // Write position
this.readIndex = 0                           // Read position
```

**Methods:**
- `_enqueue(int16Samples)`: Add samples to ring buffer
- `process(inputs, outputs)`: Generate audio frames

**Key Features:**
- Ring buffer to smooth playback
- Automatic overflow handling (circular buffer)
- Support for endOfAudio command
- Mono-to-stereo conversion

### 5. PCM Recorder Processor (pcm-recorder-processor.js)
**Type:** AudioWorkletProcessor

**Methods:**
- `process(inputs, outputs)`: Capture audio frames

**Key Features:**
- Captures from first input channel (mono)
- Creates copy of buffer (prevents recycled memory issues)
- Posts Float32Array to main thread
- Returns true to keep processor alive

## Message Protocol

### Client to Server

#### Text Message
```json
{
  "mime_type": "text/plain",
  "data": "User's text input"
}
```

#### Audio Message
```json
{
  "mime_type": "audio/pcm",
  "data": "base64-encoded-pcm-buffer"
}
```

### Server to Client

#### Turn Start
```json
{
  "type": "turn_start",
  "turn_id": "unique-turn-identifier"
}
```

#### Text Chunk
```json
{
  "type": "llm_chunk_text",
  "delta": "text chunk",
  "turn_id": "turn-id"
}
```

#### Transcript Chunk
```json
{
  "type": "llm_chunk_transcript",
  "delta": "transcript chunk",
  "turn_id": "turn-id"
}
```

#### Audio Chunk
```json
{
  "type": "llm_chunk_audio",
  "data": "base64-encoded-pcm-buffer",
  "turn_id": "turn-id"
}
```

#### Widget Payload
```json
{
  "type": "ui_widget",
  "payload": { "widget_type": "kpi_cards", "fields": [...] },
  "turn_id": "turn-id"
}
```

#### Turn Complete
```json
{
  "type": "turn_complete",
  "turn_id": "turn-id"
}
```

## Audio Specifications

### Recorder
- **Format**: PCM (Pulse Code Modulation)
- **Sample Rate**: 16,000 Hz (16kHz)
- **Bit Depth**: 16-bit signed integer (Int16)
- **Channels**: 1 (Mono)
- **Byte Rate**: 32,000 bytes/second
- **Frame Size**: 128 samples ≈ 8ms
- **Processing**: Echo cancellation + Noise suppression

### Player
- **Format**: PCM
- **Sample Rate**: 24,000 Hz (24kHz)
- **Bit Depth**: 16-bit signed integer (Int16)
- **Channels**: 1 (Mono in processing, stereo output)
- **Byte Rate**: 48,000 bytes/second
- **Buffer Duration**: 180 seconds (4.32MB)
- **Underflow Handling**: Silences (zero values)
- **Overflow Handling**: Circular buffer (overwrites oldest)

## Performance Considerations

### Memory Usage
- PCM Player Buffer: ~4.32MB (180 seconds @ 24kHz 16-bit mono)
- Ring buffer allocated once, reused
- Message history: Depends on conversation length
- Audio chunks stored as base64 in WebSocket (↑33% overhead)

### CPU Usage
- AudioWorklet processing: ~1-2% per core
- Float32↔Int16 conversion: Minimal overhead
- Base64 encoding/decoding: ~1-2% per core
- JavaScript event loop: Minimal (~<1%)

### Network Bandwidth
- Audio: 32KB/s @ 16kHz 16-bit mono (compressed formats optional)
- Text: 1-10KB per message (typical)
- Base64 overhead: +33% for binary data

### Latency
- Capture-to-send: ~40-100ms (depends on browser)
- Network round-trip: 50-200ms (varies)
- Server processing: 100-500ms
- Playback buffer: 0-500ms
- **Total E2E**: 200-1000ms typical

## Browser Compatibility

| Feature | Chrome | Firefox | Safari | Edge |
|---------|--------|---------|--------|------|
| WebSocket | ✅ | ✅ | ✅ | ✅ |
| Web Audio API | ✅ | ✅ | ✅ | ✅ |
| AudioWorklet | ✅ 77+ | ✅ 76+ | ✅ 14.1+ | ✅ 79+ |
| getUserMedia | ✅ | ✅ | ✅ | ✅ |
| Float32Array | ✅ | ✅ | ✅ | ✅ |
| Base64 encoding | ✅ | ✅ | ✅ | ✅ |

## Security Considerations

1. **Audio Permissions**: User must explicitly grant microphone access
2. **HTTPS Requirement**: Audio APIs require HTTPS in production
3. **Base64 Encoding**: Audio data is plain text in WebSocket (use WSS for production)
4. **Session ID**: Unique per connection, expires with session
5. **XSS Prevention**: All DOM updates are safe
6. **CORS**: WebSocket same-origin by default

## Future Optimization Opportunities

1. **Compression**: Use WebCodecs or OPUS codec for audio
2. **VAD**: Voice Activity Detection to reduce bandwidth
3. **Batch Processing**: Send multiple audio chunks at once
4. **Adaptive Bitrate**: Adjust audio quality based on bandwidth
5. **Audio Visualization**: Add waveform/spectrogram display
6. **Recording Export**: Allow users to download conversation history
7. **Local Processing**: Client-side speech-to-text
8. **Audio Effects**: Equalization, filters, effects
