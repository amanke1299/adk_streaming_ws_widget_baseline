/**
 * Audio Player Worklet
 * Handles real-time PCM audio playback using Web Audio API
 */

export async function startAudioPlayerWorklet() {
  try {
    // Create an AudioContext with 24kHz sample rate (matching server)
    const audioContext = new AudioContext({
      sampleRate: 24000,
    });

    console.log("AudioContext created with sample rate:", audioContext.sampleRate);

    // Load the PCM player processor worklet
    const workletURL = new URL("./pcm-player-processor.js", import.meta.url);
    await audioContext.audioWorklet.addModule(workletURL);

    // Create the audio worklet node
    const audioPlayerNode = new AudioWorkletNode(
      audioContext,
      "pcm-player-processor"
    );

    // Connect to the audio output
    audioPlayerNode.connect(audioContext.destination);

    console.log("Audio player worklet started");
    return [audioPlayerNode, audioContext];
  } catch (err) {
    console.error("Error starting audio player worklet:", err);
    throw err;
  }
}
