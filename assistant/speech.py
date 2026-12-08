import subprocess
import threading

from assistant import status


# Hide the PowerShell window that would otherwise flash on every reply.
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


_local = threading.local()


def _sapi_voice():
    """One Windows SAPI voice per thread (COM objects are thread-bound)."""
    voice = getattr(_local, "voice", None)
    if voice is None:
        import pythoncom
        import win32com.client

        pythoncom.CoInitialize()
        voice = win32com.client.Dispatch("SAPI.SpVoice")
        voice.Rate = 0
        voice.Volume = 100
        _local.voice = voice
    return voice


def _speak_powershell(text):
    text = str(text).replace("'", "''")
    command = f"""
    Add-Type -AssemblyName System.Speech;
    $speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer;
    $speaker.Rate = 0;
    $speaker.Volume = 100;
    $speaker.Speak('{text}');
    """
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
         "-WindowStyle", "Hidden", "-Command", command],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=_NO_WINDOW,
    )


def speak(text):
    """
    Speak text using the built-in Windows Speech API.
    """

    print(f"Jarvis: {text}")

    previous = status.snapshot()["mode"]
    status.set_reply(str(text))
    status.set_mode("speaking")

    try:
        try:
            # Fast, in-process Windows voice (no PowerShell start-up delay).
            _sapi_voice().Speak(str(text))
        except Exception:
            _speak_powershell(text)
    finally:
        status.set_mode(previous if previous != "speaking" else "listening")
