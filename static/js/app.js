/**
 * app.js: Multi-modal streaming UI for ADK with Audio & Text support
 * Supports switching between TEXT and AUDIO modalities for real-time interaction
 */

import { startAudioPlayerWorklet } from "./audio-player.js";
import { startAudioRecorderWorklet, stopMicrophone } from "./audio-recorder.js";

/**
 * Global State
 */
let currentModality = "TEXT";
let isConnected = false;
let isRecording = false;
let currentTurn = null;
let currentTranscript = "";
let currentWidget = null;

let websocket = null;
let audioPlayerNode = null;
let audioRecorderNode = null;
let audioPlayerContext = null;
let audioRecorderContext = null;
let micStream = null;

/**
 * DOM Elements
 */
const messagesContainer = document.getElementById("messagesContainer");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const transcript = document.getElementById("transcript");
const widgetOutput = document.getElementById("widgetOutput");
const statusIndicator = document.getElementById("statusIndicator");
const statusIndicator2 = document.getElementById("statusIndicator2");
const connectionStatus = document.getElementById("connectionStatus");
const connStatus = document.getElementById("connStatus");
const modalityButtons = document.querySelectorAll(".btn-modality");
const audioControls = document.getElementById("audioControls");
const startAudioBtn = document.getElementById("startAudioBtn");
const stopAudioBtn = document.getElementById("stopAudioBtn");

/**
 * Utility Functions
 */
const addMessage = (text, type = "system") => {
  const msg = document.createElement("div");
  msg.className = `message ${type}`;
  msg.textContent = text;
  messagesContainer.appendChild(msg);
  messagesContainer.scrollTop = messagesContainer.scrollHeight;
};

const updateConnectionStatus = (connected) => {
  isConnected = connected;
  const indicator = connected ? "connected" : "";
  const statusText = connected ? "Connected" : "Disconnected";
  const statusClass = connected ? "connected" : "disconnected";

  statusIndicator.className = `status-indicator ${indicator}`;
  statusIndicator2.className = `status-indicator ${indicator}`;
  connectionStatus.textContent = statusText;
  connStatus.className = `connection-status ${statusClass}`;
  connStatus.querySelector("span:last-child").textContent = statusText;

  messageInput.disabled = !connected;
  sendBtn.disabled = !connected;
};

const base64ToArray = (base64) => {
  const binaryString = window.atob(base64);
  const len = binaryString.length;
  const bytes = new Uint8Array(len);
  for (let i = 0; i < len; i++) {
    bytes[i] = binaryString.charCodeAt(i);
  }
  return bytes.buffer;
};

const arrayBufferToBase64 = (buffer) => {
  let binary = "";
  const bytes = new Uint8Array(buffer);
  const len = bytes.byteLength;
  for (let i = 0; i < len; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return window.btoa(binary);
};

const sendMessage = (payload) => {
  if (websocket && websocket.readyState === WebSocket.OPEN) {
    websocket.send(JSON.stringify(payload));
  } else {
    addMessage("Error: WebSocket not connected", "error");
  }
};

/**
 * WebSocket Connection
 */
const connectWebSocket = () => {
  const sessionId = Math.random().toString().substring(2, 11);
  const responseModality = currentModality;
  const wsUrl = `ws://${location.host}/ws/${sessionId}?response_modality=${responseModality}`;

  console.log(`Connecting to ${wsUrl}...`);
  addMessage(`Connecting with ${responseModality} modality...`, "system");

  websocket = new WebSocket(wsUrl);

  websocket.onopen = () => {
    console.log("WebSocket connected");
    updateConnectionStatus(true);
    addMessage("✓ Connected to AI Agent", "system");
  };

  websocket.onmessage = (event) => {
    try {
      const msg = JSON.parse(event.data);
      console.log("[FROM SERVER]", msg);

      // Handle keepalive ping from server
      if (msg.type === "keepalive") {
        console.debug("Received keepalive ping from server");
        // No response needed, connection is still alive
        return;
      }

      // Handle server ready
      if (msg.type === "server_ready") {
        console.log("Server ready:", msg);
        addMessage(`✓ Connected with ${msg.response_modality} modality`, "system");
        return;
      }

      // Handle server errors
      if (msg.type === "error") {
        console.error("Server error:", msg.message);
        addMessage(`❌ Server error: ${msg.message}`, "error");
        return;
      }

      // Handle turn start
      if (msg.type === "turn_start") {
        currentTurn = msg.turn_id;
        currentTranscript = "";
        currentWidget = null;
        transcript.textContent = "";
        widgetOutput.textContent = "";
        addMessage("🔄 New turn started...", "system");
      }

      // Handle transcript/text chunks
      if ((msg.type === "llm_chunk_transcript" || msg.type === "llm_chunk_text") && msg.turn_id === currentTurn) {
        currentTranscript += msg.delta || "";
        transcript.textContent = currentTranscript;
        addMessage(msg.delta || "", "agent");
      }

      // Handle audio chunks
      if (msg.type === "llm_chunk_audio" && audioPlayerNode && msg.turn_id === currentTurn) {
        try {
          const audioBuffer = base64ToArray(msg.data);
          audioPlayerNode.port.postMessage(audioBuffer);
        } catch (err) {
          console.error("Error playing audio:", err);
        }
      }

      // Handle UI widget
      if (msg.type === "ui_widget" && msg.turn_id === currentTurn) {
        console.log("Widget message received:", msg);
        currentWidget = msg.payload;
        const widgetDisplay = {
          widget_type: msg.widget_type,
          payload: msg.payload
        };
        widgetOutput.textContent = JSON.stringify(widgetDisplay, null, 2);
        addMessage(`🎨 Widget received: ${msg.widget_type}`, "system");
        console.log("Widget displayed in UI", widgetDisplay);
      }

      // Handle turn complete
      if (msg.type === "turn_complete") {
        addMessage("✓ Turn complete", "system");
        messageInput.focus();
      }

      // Handle interruption
      if (msg.interrupted) {
        if (audioPlayerNode) {
          audioPlayerNode.port.postMessage({ command: "endOfAudio" });
        }
        addMessage("⏸️ Interrupted", "system");
      }
    } catch (err) {
      console.error("Error processing message:", err);
      addMessage(`Error: ${err.message}`, "error");
    }
  };

  websocket.onclose = () => {
    console.log("WebSocket disconnected");
    updateConnectionStatus(false);
    addMessage("✗ Disconnected from server", "system");
    
    // Attempt to reconnect after 3 seconds
    setTimeout(() => {
      console.log("Attempting to reconnect...");
      connectWebSocket();
    }, 3000);
  };

  websocket.onerror = (error) => {
    console.error("WebSocket error:", error);
    addMessage(`WebSocket error: ${error}`, "error");
  };
};

/**
 * Audio Handling
 */
const audioRecorderHandler = (pcmData) => {
  if (isRecording && websocket && websocket.readyState === WebSocket.OPEN) {
    sendMessage({
      mime_type: "audio/pcm",
      data: arrayBufferToBase64(pcmData),
    });
  }
};

const startAudio = async () => {
  try {
    addMessage("🎤 Initializing audio...", "system");

    // Start audio player
    [audioPlayerNode, audioPlayerContext] = await startAudioPlayerWorklet();
    console.log("Audio player initialized");

    // Start audio recorder
    [audioRecorderNode, audioRecorderContext, micStream] = await startAudioRecorderWorklet(audioRecorderHandler);
    console.log("Audio recorder initialized");

    isRecording = true;
    startAudioBtn.disabled = true;
    stopAudioBtn.disabled = false;
    statusIndicator.classList.add("recording");
    addMessage("✓ Audio capture started", "system");
  } catch (err) {
    console.error("Error starting audio:", err);
    addMessage(`Error starting audio: ${err.message}`, "error");
  }
};

const stopAudio = () => {
  try {
    if (audioPlayerNode) {
      audioPlayerNode.port.postMessage({ command: "endOfAudio" });
    }

    if (micStream) {
      stopMicrophone(micStream);
    }

    if (audioPlayerContext) {
      audioPlayerContext.close();
    }

    if (audioRecorderContext) {
      audioRecorderContext.close();
    }

    isRecording = false;
    startAudioBtn.disabled = false;
    stopAudioBtn.disabled = true;
    statusIndicator.classList.remove("recording");
    addMessage("✓ Audio capture stopped", "system");
  } catch (err) {
    console.error("Error stopping audio:", err);
    addMessage(`Error stopping audio: ${err.message}`, "error");
  }
};

/**
 * Event Listeners
 */

// Modality selection
modalityButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    const modality = btn.getAttribute("data-modality");

    // Update UI
    modalityButtons.forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");

    // Update state
    currentModality = modality;
    audioControls.style.display = modality === "AUDIO" ? "flex" : "none";

    // Stop audio if switching away from AUDIO
    if (modality !== "AUDIO" && isRecording) {
      stopAudio();
    }

    // Reconnect with new modality
    if (websocket) {
      websocket.close();
    }
    setTimeout(connectWebSocket, 500);
  });
});

// Audio controls
startAudioBtn.addEventListener("click", startAudio);
stopAudioBtn.addEventListener("click", stopAudio);

// Message sending
const sendTextMessage = () => {
  const text = messageInput.value.trim();
  if (!text) return;

  addMessage(`You: ${text}`, "user");
  messageInput.value = "";

  sendMessage({
    mime_type: "text/plain",
    data: text,
  });
};

sendBtn.addEventListener("click", sendTextMessage);
messageInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") {
    sendTextMessage();
  }
});

/**
 * Initialization
 */
console.log("ADK Streaming UI initialized");
updateConnectionStatus(false);
connectWebSocket();

// Auto-show audio controls if audio is default
if (currentModality === "AUDIO") {
  audioControls.style.display = "flex";
}
