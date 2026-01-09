/**
 * PCM Recorder Processor
 * Audio Worklet that captures microphone audio and converts it to PCM format
 */

class PCMRecorderProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
  }

  /**
   * Process audio samples from the microphone
   * Called ~128 times per second by the Web Audio API
   */
  process(inputs, outputs, parameters) {
    if (inputs.length > 0 && inputs[0].length > 0) {
      // Get the first channel (mono)
      const inputChannel = inputs[0][0];

      // Create a copy to avoid issues with recycled memory
      const inputCopy = new Float32Array(inputChannel);

      // Send the audio data to the main thread for processing
      this.port.postMessage(inputCopy);
    }

    // Keep the processor alive
    return true;
  }
}

registerProcessor("pcm-recorder-processor", PCMRecorderProcessor);
