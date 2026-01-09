/**
 * Audio Recorder Worklet
 * Handles real-time PCM audio capture using Web Audio API
 */

export async function startAudioRecorderWorklet(audioRecorderHandler) {
  try {
    // Create an AudioContext with 16kHz sample rate
    const audioRecorderContext = new AudioContext({ sampleRate: 16000 });

    console.log("AudioContext sample rate:", audioRecorderContext.sampleRate);

    // Load the PCM recorder processor worklet
    const workletURL = new URL("./pcm-recorder-processor.js", import.meta.url);
    await audioRecorderContext.audioWorklet.addModule(workletURL);

    // Request microphone access
    const micStream = await navigator.mediaDevices.getUserMedia({
      audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true },
    });

    const source = audioRecorderContext.createMediaStreamSource(micStream);

    // Create the audio worklet node
    const audioRecorderNode = new AudioWorkletNode(
      audioRecorderContext,
      "pcm-recorder-processor"
    );

    // Connect microphone to the worklet
    source.connect(audioRecorderNode);

    // Handle messages from the worklet
    audioRecorderNode.port.onmessage = (event) => {
      // Convert Float32 to 16-bit PCM
      const pcmData = convertFloat32ToPCM(event.data);

      // Send to the handler
      audioRecorderHandler(pcmData);
    };

    console.log("Audio recorder worklet started");
    return [audioRecorderNode, audioRecorderContext, micStream];
  } catch (err) {
    console.error("Error starting audio recorder worklet:", err);
    throw err;
  }
}

/**
 * Stop the microphone stream
 */
export function stopMicrophone(micStream) {
  if (micStream) {
    micStream.getTracks().forEach((track) => track.stop());
    console.log("Microphone stopped");
  }
}

/**
 * Convert Float32 samples to 16-bit PCM
 */
function convertFloat32ToPCM(inputData) {
  // Create an Int16Array of the same length
  const pcm16 = new Int16Array(inputData.length);

  for (let i = 0; i < inputData.length; i++) {
    // Scale float value (-1 to 1) to 16-bit PCM range
    const s = Math.max(-1, Math.min(1, inputData[i]));
    pcm16[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
  }

  // Return the underlying ArrayBuffer
  return pcm16.buffer;
}
