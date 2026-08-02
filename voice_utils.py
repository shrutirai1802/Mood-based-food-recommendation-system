"""
voice_utils.py
--------------
Converts recorded voice (from st.audio_input, WAV format) into text
using SpeechRecognition's free Google Web Speech API wrapper.

Note: recognize_google() uses a free, keyless endpoint intended for
light/demo use. It requires an internet connection. For production
use, swap in a paid engine (Google Cloud Speech, Whisper API, etc.).
"""

import speech_recognition as sr


def transcribe_audio(audio_file) -> str:
    """
    audio_file: a file-like object in WAV format (e.g. the object
    returned by st.audio_input()).
    Returns the transcribed text, or "" if it couldn't be understood.
    """
    if audio_file is None:
        return ""

    recognizer = sr.Recognizer()
    try:
        audio_file.seek(0)  # make sure we read from the start
        with sr.AudioFile(audio_file) as source:
            audio_data = recognizer.record(source)
        return recognizer.recognize_google(audio_data)
    except sr.UnknownValueError:
        return ""  # speech was unintelligible
    except sr.RequestError:
        return ""  # API/network error
    except Exception:
        return ""
