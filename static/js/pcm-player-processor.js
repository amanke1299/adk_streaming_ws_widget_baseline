/**
 * PCM Player Processor
 * Audio Worklet that buffers and plays PCM audio data received from the main thread
 */

class PCMPlayerProcessor extends AudioWorkletProcessor {
  constructor() {
    super();

    // Ring buffer to store PCM samples (24kHz x 180 seconds = 4.32M samples)
    this.bufferSize = 24000 * 180;
    this.buffer = new Float32Array(this.bufferSize);
    this.writeIndex = 0;
    this.readIndex = 0;

    // Handle incoming messages from main thread
    this.port.onmessage = (event) => {
      if (event.data.command === "endOfAudio") {
        // Clear the buffer
        this.readIndex = this.writeIndex;
        console.log("endOfAudio received, clearing buffer");
        return;
      }

      // Decode Int16 PCM data to float and enqueue
      const int16Samples = new Int16Array(event.data);
      this._enqueue(int16Samples);
    };
  }

  /**
   * Enqueue Int16 PCM samples into the ring buffer
   */
  _enqueue(int16Samples) {
    for (let i = 0; i < int16Samples.length; i++) {
      // Convert 16-bit integer to float in range [-1, 1]
      const floatVal = int16Samples[i] / 32768;

      // Store in ring buffer
      this.buffer[this.writeIndex] = floatVal;
      this.writeIndex = (this.writeIndex + 1) % this.bufferSize;

      // Handle overflow (wrap around, overwriting oldest samples)
      if (this.writeIndex === this.readIndex) {
        this.readIndex = (this.readIndex + 1) % this.bufferSize;
      }
    }
  }

  /**
   * Process audio samples
   * Called ~128 times per second by the Web Audio API
   */
  process(inputs, outputs, parameters) {
    const output = outputs[0];
    const framesPerBlock = output[0].length;

    for (let frame = 0; frame < framesPerBlock; frame++) {
      // Read sample from buffer
      const sample = this.buffer[this.readIndex];

      // Write to output (mono, copy to both channels if stereo)
      output[0][frame] = sample;
      if (output.length > 1) {
        output[1][frame] = sample;
      }

      // Advance read index if not underflowing
      if (this.readIndex !== this.writeIndex) {
        this.readIndex = (this.readIndex + 1) % this.bufferSize;
      }
    }

    // Keep the processor alive
    return true;
  }
}

registerProcessor("pcm-player-processor", PCMPlayerProcessor);
