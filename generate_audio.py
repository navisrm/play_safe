"""
Generate the warning audio file (assets/warning.wav).

Creates a 3-beep alert tone followed by silence.
On macOS, also attempts to generate a spoken warning using the 'say' command.
"""

import os
import wave
import struct
import math
import platform
import subprocess

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
OUTPUT_FILE = os.path.join(ASSETS_DIR, "warning.wav")

SAMPLE_RATE = 22050
CHANNELS = 1
SAMPLE_WIDTH = 2  # 16-bit


def generate_tone(frequency, duration_ms, volume=0.7):
    """Generate a sine wave tone as raw PCM samples."""
    num_samples = int(SAMPLE_RATE * duration_ms / 1000)
    samples = []
    for i in range(num_samples):
        t = i / SAMPLE_RATE
        value = volume * math.sin(2 * math.pi * frequency * t)
        # Apply fade-in/fade-out to avoid clicks (10ms)
        fade_samples = int(SAMPLE_RATE * 0.01)
        if i < fade_samples:
            value *= i / fade_samples
        elif i > num_samples - fade_samples:
            value *= (num_samples - i) / fade_samples
        samples.append(int(value * 32767))
    return samples


def generate_silence(duration_ms):
    """Generate silence as raw PCM samples."""
    num_samples = int(SAMPLE_RATE * duration_ms / 1000)
    return [0] * num_samples


def write_wav(filename, samples):
    """Write raw PCM samples to a WAV file."""
    with wave.open(filename, "w") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(SAMPLE_WIDTH)
        wf.setframerate(SAMPLE_RATE)
        data = struct.pack(f"<{len(samples)}h", *samples)
        wf.writeframes(data)


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)

    # Try generating spoken warning using macOS 'say' command
    if platform.system() == "Darwin":
        try:
            spoken_file = os.path.join(ASSETS_DIR, "spoken_warning.aiff")
            subprocess.run([
                "say", "-o", spoken_file,
                "Please step back from the TV"
            ], check=True, timeout=10)

            # Convert AIFF to WAV using afconvert
            subprocess.run([
                "afconvert", "-f", "WAVE", "-d", "LEI16@22050",
                spoken_file, OUTPUT_FILE
            ], check=True, timeout=10)

            os.remove(spoken_file)
            size_kb = os.path.getsize(OUTPUT_FILE) / 1024
            print(f"[Audio] Generated spoken warning: {OUTPUT_FILE} ({size_kb:.0f} KB)")
            return

        except (subprocess.CalledProcessError, FileNotFoundError, OSError) as e:
            print(f"[Audio] Could not generate spoken warning ({e}), "
                  "falling back to tone-based alert")

    # Fallback: generate a 3-beep alert tone
    # Pattern: beep - pause - beep - pause - beep
    samples = []
    for i in range(3):
        samples.extend(generate_tone(880, 200))   # A5 note, 200ms
        if i < 2:
            samples.extend(generate_silence(150))  # 150ms pause

    # Trailing silence
    samples.extend(generate_silence(200))

    write_wav(OUTPUT_FILE, samples)
    size_kb = os.path.getsize(OUTPUT_FILE) / 1024
    print(f"[Audio] Generated alert tone: {OUTPUT_FILE} ({size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
