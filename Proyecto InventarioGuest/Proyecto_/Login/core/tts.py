import threading
from .settings import load_settings

_engine = None
try:
    import pyttsx3
    _engine = pyttsx3.init()
except Exception:
    _engine = None

def speak(text: str):
    "Speak text asynchronously if TTS is enabled and engine available."
    try:
        if not text:
            return
        settings = load_settings()
        if not settings.get("accessibility", {}).get("tts_enabled", True):
            return
        if _engine is None:
            return  # fail silently
        def _run():
            try:
                _engine.say(text)
                _engine.runAndWait()
            except Exception:
                pass
        threading.Thread(target=_run, daemon=True).start()
    except Exception:
        pass
