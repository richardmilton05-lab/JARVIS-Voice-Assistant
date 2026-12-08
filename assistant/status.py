"""
Shared JARVIS state, read by the animated UI (assistant/ui.py).

States: "starting", "locked", "listening", "thinking", "speaking", "offline"
"""

import threading

_lock = threading.Lock()
_state = {"mode": "starting", "heard": "", "reply": ""}


def set_mode(mode):
    with _lock:
        _state["mode"] = mode


def set_heard(text):
    with _lock:
        _state["heard"] = text
        _state["reply"] = ""


def set_reply(text):
    with _lock:
        _state["reply"] = text


def snapshot():
    with _lock:
        return dict(_state)
