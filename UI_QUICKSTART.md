# UI Quick Start Guide

## Overview
The enhanced UI supports both TEXT and AUDIO modalities for interacting with the ADK streaming agent.

## Getting Started

### Prerequisites
- Modern web browser (Chrome 77+, Firefox 76+, Safari 14.1+)
- Python backend server running on port 8090
- Internet connection (for microphone/audio on HTTPS)

### Starting the Server
```bash
cd /path/to/adk_streaming_ws_widget_baseline
uvicorn app.main:app --port 8090
```

### Accessing the UI
1. Open your browser and navigate to: `http://localhost:8090`
2. Wait for the connection status to show "Connected"
3. Choose your interaction modality below

## Usage Modes

### TEXT Mode (Default)
1. Click the **📝 Text** button (if not already selected)
2. Type your message in the input field
3. Press Enter or click the **Send** button
4. View the response in the main panel
5. Transcript and widget outputs appear in the right panel

**Example queries:**
- "Give me KPI summary for AAPL"
- "Compare SCHD vs VYM"
- "What's the current market status?"

### AUDIO Mode
1. Click the **🎤 Audio** button
2. You'll see audio controls appear
3. Click **🎤 Start Audio** button
4. Allow microphone access when prompted
5. Speak naturally to the agent
6. Audio plays back automatically
7. Click **⏹️ Stop Audio** to stop recording

**Audio Features:**
- Real-time speech capture at 16kHz
- Echo cancellation enabled
- Noise suppression enabled
- Automatic playback of agent responses

## UI Components

### Header
- Application title and description
- Simple and clean design

### Control Bar
- **Modality Selector**: Switch between TEXT and AUDIO modes
- **Audio Controls**: Start/Stop audio (visible in AUDIO mode)
- **Connection Status**: Shows connection state with pulse animation

### Main Panel
- **Message History**: Shows all messages and agent responses
- **Input Field**: For typing messages (TEXT mode) or audio indication (AUDIO mode)
- **Send Button**: Sends text messages

### Side Panel
- **Connection Status**: Current connection state
- **Transcript Panel**: Shows speech-to-text transcript (AUDIO mode) or text responses
- **Widget Output**: Displays JSON payloads from AI widget tools

## Features

### Real-Time Interaction
- Instant text message sending
- Continuous audio streaming
- Live transcript display
- Real-time agent responses

### Status Indicators
- 🟢 Green: Connected to server
- 🔴 Red: Disconnected
- 🟡 Yellow: Recording audio (pulsing)

### Message Types
- **Blue messages**: Your text input
- **Light blue messages**: Agent responses
- **Gray messages**: System notifications
- **Red messages**: Error notifications

### Widget Support
- Automatic rendering of widget payloads
- JSON display in the widget panel
- Support for custom UI components

## Troubleshooting

### Connection Issues
- **Problem**: "Disconnected" status
- **Solution**: 
  - Check if backend server is running
  - Verify port 8090 is accessible
  - Try refreshing the page
  - Auto-reconnection happens every 3 seconds

### Microphone Access Issues
- **Problem**: Microphone not detected
- **Solution**:
  - Check browser permissions in settings
  - Allow microphone access when prompted
  - Ensure no other apps are using the microphone
  - Try a different browser

### Audio Playback Issues
- **Problem**: Can't hear audio responses
- **Solution**:
  - Check system audio is not muted
  - Verify speaker volume is set
  - Check browser audio is not muted
  - Ensure audio mode is selected

### No Response from Agent
- **Problem**: Agent not responding
- **Solution**:
  - Verify connection status is "Connected"
  - Check browser console for errors (F12)
  - Try sending a simple test message
  - Restart the backend server

## Keyboard Shortcuts
- **Enter**: Send text message (in TEXT mode)
- **F12**: Open browser developer console (for debugging)

## Tips and Best Practices

### For TEXT Mode
- Use clear, specific queries
- Avoid very long messages
- Be concise for better responses

### For AUDIO Mode
- Speak clearly and at normal pace
- Avoid background noise
- Wait for agent response before speaking again
- Use headphones to avoid echo

### General
- Keep browser window in focus
- Check network connection quality
- Close unnecessary browser tabs for better performance
- Test with simple queries first

## System Requirements
- **Browser**: Chrome, Firefox, Safari (modern versions)
- **RAM**: 512MB minimum
- **Network**: Broadband connection recommended
- **Audio**: Microphone and speakers (for audio mode)
- **SSL/TLS**: HTTPS required for microphone on production

## Support
For issues or feature requests:
1. Check the browser console (F12) for errors
2. Review the UI_ENHANCEMENTS.md documentation
3. Check application logs on the backend server
4. Review the ADK documentation: https://github.com/google/adk-docs

## References
- [ADK Documentation](https://github.com/google/adk-docs)
- [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API)
- [WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
