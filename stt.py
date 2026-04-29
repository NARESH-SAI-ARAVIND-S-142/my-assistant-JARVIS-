"""
JARVIS Speech-to-Text — Records voice and transcribes using faster-whisper.
Uses CTranslate2 int8 quantization for 4-6x speedup over original whisper on CPU.
"""

import ctypes
import os
import struct
import sys
import tempfile
import time
import wave

import config

# ─── Suppress ALSA/JACK warnings ────────────────────────────────
# These are harmless noise from PyAudio on Linux
try:
    _alsa_error_handler = ctypes.CFUNCTYPE(
        None, ctypes.c_char_p, ctypes.c_int,
        ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p
    )(lambda *args: None)
    _asound = ctypes.cdll.LoadLibrary("libasound.so.2")
    _asound.snd_lib_error_set_handler(_alsa_error_handler)
except Exception:
    pass  # Not critical if this fails

import pyaudio

# ─── Load faster-whisper model once ─────────────────────────────
_model = None


def _get_model():
    """Lazily load the faster-whisper model (singleton)."""
    global _model
    if _model is not None:
        return _model

    from faster_whisper import WhisperModel

    print(f"[STT] Loading faster-whisper '{config.WHISPER_MODEL}' model (int8)...")
    start = time.time()
    _model = WhisperModel(
        config.WHISPER_MODEL,
        device="cpu",
        compute_type="int8",          # int8 = fastest on CPU
        cpu_threads=config.CPU_THREADS,
    )
    elapsed = time.time() - start
    print(f"[STT] ✓ Model loaded in {elapsed:.1f}s")
    return _model


def _calculate_rms(data: bytes) -> float:
    """Calculate root mean square (volume level) of audio chunk."""
    count = len(data) // 2  # 16-bit = 2 bytes per sample
    if count == 0:
        return 0
    shorts = struct.unpack(f"<{count}h", data)
    sum_squares = sum(s * s for s in shorts)
    return (sum_squares / count) ** 0.5


def _record_audio() -> str | None:
    """
    Record audio from the microphone until silence is detected.
    Returns the path to a temporary WAV file, or None on failure.
    """
    try:
        audio = pyaudio.PyAudio()
    except Exception as e:
        print(f"[STT] ✗ Could not initialize audio: {e}")
        print("[STT]   Make sure a microphone is connected.")
        print("[STT]   On Linux, install: sudo apt install portaudio19-dev")
        return None

    # Find a working input device
    try:
        device_info = audio.get_default_input_device_info()
    except IOError:
        print("[STT] ✗ No microphone found!")
        print("[STT]   Connect a microphone and try again.")
        audio.terminate()
        return None

    try:
        stream = audio.open(
            format=pyaudio.paInt16,
            channels=config.AUDIO_CHANNELS,
            rate=config.AUDIO_SAMPLE_RATE,
            input=True,
            frames_per_buffer=config.AUDIO_CHUNK_SIZE,
        )
    except Exception as e:
        print(f"[STT] ✗ Could not open microphone stream: {e}")
        audio.terminate()
        return None

    print("[STT] 🎤 Listening... (speak now)")

    frames = []
    silent_chunks = 0
    has_speech = False
    chunks_per_second = config.AUDIO_SAMPLE_RATE // config.AUDIO_CHUNK_SIZE
    silence_chunks_needed = int(config.SILENCE_DURATION * chunks_per_second)
    max_chunks = int(config.MAX_RECORD_SECONDS * chunks_per_second)

    try:
        for _ in range(max_chunks):
            data = stream.read(config.AUDIO_CHUNK_SIZE, exception_on_overflow=False)
            frames.append(data)
            rms = _calculate_rms(data)

            if rms > config.SILENCE_THRESHOLD:
                silent_chunks = 0
                has_speech = True
            else:
                silent_chunks += 1

            # Stop after enough silence AFTER speech was detected
            if has_speech and silent_chunks >= silence_chunks_needed:
                break
    except Exception as e:
        print(f"[STT] ⚠ Recording error: {e}")
    finally:
        stream.stop_stream()
        stream.close()
        audio.terminate()

    if not has_speech:
        print("[STT] No speech detected.")
        return None

    print("[STT] ✓ Recording complete.")

    # Save to temporary WAV file
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    try:
        with wave.open(tmp.name, "wb") as wf:
            wf.setnchannels(config.AUDIO_CHANNELS)
            wf.setsampwidth(config.AUDIO_FORMAT_WIDTH)
            wf.setframerate(config.AUDIO_SAMPLE_RATE)
            wf.writeframes(b"".join(frames))
        return tmp.name
    except Exception as e:
        print(f"[STT] ✗ Failed to save audio: {e}")
        return None


def listen() -> str:
    """
    Record audio from the microphone and transcribe it.
    Returns the transcribed text, or empty string on failure.
    """
    audio_path = _record_audio()
    if audio_path is None:
        return ""

    try:
        model = _get_model()
        print("[STT] 🔄 Transcribing...")
        start = time.time()

        # faster-whisper API: returns segments iterator + info
        segments, info = model.transcribe(
            audio_path,
            language=config.WHISPER_LANGUAGE,
            beam_size=config.WHISPER_BEAM_SIZE,
            best_of=config.WHISPER_BEST_OF,
            temperature=config.WHISPER_TEMPERATURE,
            condition_on_previous_text=False,
            vad_filter=True,              # skip silence segments automatically
            vad_parameters=dict(
                min_silence_duration_ms=300,
            ),
        )

        # Collect text from all segments
        text = " ".join(seg.text.strip() for seg in segments).strip()

        elapsed = time.time() - start
        print(f'[STT] ✓ Transcribed in {elapsed:.1f}s: "{text}"')
        return text

    except Exception as e:
        print(f"[STT] ✗ Transcription failed: {e}")
        return ""

    finally:
        # Clean up temp file
        try:
            os.unlink(audio_path)
        except OSError:
            pass


# ─── Quick test ──────────────────────────────────────────────────
if __name__ == "__main__":
    print("Testing JARVIS STT (faster-whisper)...")
    print("Say something when you see 'Listening...'")
    text = listen()
    if text:
        print(f"You said: {text}")
    else:
        print("No speech detected or transcription failed.")
