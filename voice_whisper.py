# voice_whisper.py
import os
import wave
import tempfile
import sounddevice as sd
import whisper

# Load Whisper model once (choose: tiny, base, small, medium, large)
# "small" is a good balance. Change via WHISPER_MODEL env if you want.
_MODEL_NAME = os.getenv("WHISPER_MODEL", "small")
_MODEL = whisper.load_model(_MODEL_NAME, device="cpu")  # use "cuda" if you have a GPU


def _record_wav(duration=6, fs=16000):
    """Record mono 16-bit PCM audio from the default microphone."""
    print("🎙️ Listening...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype="int16")
    sd.wait()
    return audio, fs


def _save_wav(audio, fs, path):
    """Save numpy int16 mono audio to WAV."""
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(fs)
        wf.writeframes(audio.tobytes())


def listen_whisper(duration=6, language="en"):
    """
    Record audio and return transcribed text using local Whisper (no API key).
    Returns None if nothing intelligible was heard.
    """
    audio, fs = _record_wav(duration=duration, fs=16000)

    tmpfile = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmpfile.close()
    try:
        _save_wav(audio, fs, tmpfile.name)
        # fp16=False for CPU
        result = _MODEL.transcribe(tmpfile.name, language=language, fp16=False, verbose=False)
        text = (result.get("text") or "").strip()
        if text:
            print(f"🗣️ You said (Whisper): {text}")
            return text
        return None
    finally:
        try:
            os.remove(tmpfile.name)
        except OSError:
            pass
