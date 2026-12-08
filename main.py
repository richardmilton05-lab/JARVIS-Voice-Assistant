import os
import sys
import threading

# When started without a console (pythonw / Desktop shortcut), write the
# console output to logs/jarvis.log instead.
if sys.stdout is None:
    _log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
    os.makedirs(_log_dir, exist_ok=True)
    sys.stdout = sys.stderr = open(
        os.path.join(_log_dir, "jarvis.log"), "w", encoding="utf-8", buffering=1
    )

from assistant.listener import listen
from assistant.speech import speak
from assistant.brain import process
from assistant.automation import create_desktop_folder
from assistant import config, status


# ==========================================
# CREATE DESKTOP FOLDER
# ==========================================

create_desktop_folder("JARVIS")


# ==========================================
# JARVIS SETTINGS
# ==========================================

WAKE_PHRASES = [
    "launch"
]

LOCK_PHRASES = [
    "lock jarvis",
    "go to sleep",
    "sleep jarvis"
]


# ==========================================
# Check Wake / Lock Phrase
# ==========================================

def is_wake_command(command):

    command = command.lower().strip()

    return any(phrase in command for phrase in WAKE_PHRASES)


def is_lock_command(command):

    command = command.lower().strip()

    return any(phrase in command for phrase in LOCK_PHRASES)


# ==========================================
# Locked message
# ==========================================

def show_locked():

    status.set_mode("locked")

    print()
    print("🔒 Jarvis is locked.")
    print("Say 'Launch jarvis' to activate.")
    print()


# ==========================================
# JARVIS Voice Loop
# ==========================================

stop_event = threading.Event()


def jarvis_loop(ui=None):

    print()
    print("========================================")
    print("             JARVIS AI")
    print("========================================")
    print()

    # Load the local AI model in the background so the first
    # question is answered quickly.
    if config.USE_OPENJARVIS:
        from assistant.openjarvis_bridge import warm_up
        threading.Thread(target=warm_up, daemon=True).start()

    speak("Jarvis is online.")

    show_locked()

    unlocked = False
    running = True

    try:

        while running and not stop_event.is_set():

            status.set_mode("listening" if unlocked else "locked")

            command = listen()

            if stop_event.is_set():
                break

            if command == "":
                continue

            # ------------------------------ LOCKED MODE

            if not unlocked:

                if is_wake_command(command):

                    unlocked = True

                    status.set_heard(command)

                    speak("I'm listening.")

                    print()
                    print("🔓 Jarvis unlocked.")
                    print()

                continue

            # ------------------------------ UNLOCKED MODE

            status.set_heard(command)

            if is_lock_command(command):

                speak("Locking Jarvis.")

                unlocked = False

                show_locked()

                continue

            running = process(command)

    except Exception as e:

        print(f"JARVIS error: {e}")

    status.set_mode("offline")

    print()
    print("Jarvis has shut down.")

    if ui is not None:
        ui.close_from_thread()


# ==========================================
# Start
# ==========================================

if __name__ == "__main__":

    if config.SHOW_UI:

        from assistant.ui import JarvisUI

        ui = JarvisUI(on_close=stop_event.set)

        threading.Thread(target=jarvis_loop, args=(ui,), daemon=True).start()

        ui.run()

        # Window closed: give JARVIS a moment to say goodbye, then exit.
        stop_event.set()
        os._exit(0)

    else:

        jarvis_loop()
