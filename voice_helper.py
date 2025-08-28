import speech_recognition as sr
import pyttsx3
import sounddevice as sd
import numpy as np
import wavio

# Initialize TTS engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def speak(text):
    """Speak out text"""
    engine.say(text)
    engine.runAndWait()

def listen(duration=20, fs=44100):
    """
    Record audio from microphone using sounddevice and recognize it with Google.
    :param duration: seconds to record
    :param fs: sample rate
    """
    r = sr.Recognizer()
    try:
        print("🎤 Listening...")
        # Record audio
        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
        sd.wait()  # Wait until recording is finished

        # Save temporary WAV
        wavio.write("temp.wav", recording, fs, sampwidth=2)

        # Use speech recognition
        with sr.AudioFile("temp.wav") as source:
            audio = r.record(source)

        command = r.recognize_google(audio)
        print(f"🗣 You said: {command}")
        return command

    except sr.UnknownValueError:
        speak("Sorry, I did not catch that. Please repeat.")
        return None
    except sr.RequestError:
        speak("Speech service is unavailable.")
        return None
    except Exception as e:
        speak(f"Error capturing voice: {str(e)}")
        return None
