"""
Bridge between the JARVIS voice loop and Stanford's OpenJarvis framework.

Voice text -> OpenJarvis agent (with JARVIS desktop tools) -> spoken reply.

Engine choice:
  1. Local Ollama model (private, free) if Ollama is running.
  2. Otherwise OpenJarvis' cloud engine using OPENAI_API_KEY.
  3. If OpenJarvis fails entirely, fall back to assistant/ai.py.
"""

import concurrent.futures
import os
import re
from pathlib import Path

from assistant import config

# Keep all OpenJarvis config/data inside this project folder.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
os.environ.setdefault("OPENJARVIS_HOME", str(_PROJECT_ROOT / "openjarvis_home"))
# Keep the local model fully on the GPU (OpenJarvis defaults to 16k context).
os.environ.setdefault("JARVIS_NUM_CTX", str(config.OPENJARVIS_CONTEXT))

_jarvis = None
_engine_label = None

SYSTEM_STYLE = (
    f"You are {config.ASSISTANT_NAME}, a voice assistant on {config.USER_NAME}'s "
    "Windows PC. Your reply is read aloud, so answer in one to three short "
    "spoken sentences with no markdown, lists or code. Use the jarvis_* tools "
    "when the user asks you to open, search or check something on the PC. "
    "Request: "
)


def _local_engine_ready():
    try:
        from openjarvis.engine.ollama import OllamaEngine  # noqa: F401
        from openjarvis.engine._discovery import get_engine
        from openjarvis.core.config import load_config

        found = get_engine(load_config(), "ollama")
        return found is not None
    except Exception:
        return False


def _get_jarvis():
    global _jarvis, _engine_label
    if _jarvis is not None:
        return _jarvis

    from openjarvis import Jarvis
    import assistant.jarvis_tools  # noqa: F401  (registers JARVIS tools)

    if config.OPENJARVIS_ENGINE in ("auto", "ollama") and _local_engine_ready():
        _jarvis = Jarvis(engine_key="ollama", model=config.OPENJARVIS_LOCAL_MODEL)
        _engine_label = f"local {config.OPENJARVIS_LOCAL_MODEL}"
    elif config.OPENJARVIS_ENGINE in ("auto", "cloud"):
        _jarvis = Jarvis(engine_key="cloud", model=config.OPENJARVIS_CLOUD_MODEL)
        _engine_label = f"cloud {config.OPENJARVIS_CLOUD_MODEL}"
    else:
        raise RuntimeError("Ollama selected but not running (run: ollama serve).")

    print(f"[OpenJarvis] using {_engine_label}")
    return _jarvis


def engine_label():
    return _engine_label or "not started"


def _clean_for_speech(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)  # qwen3 reasoning
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"[*_#`>|]", "", text)
    text = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def ask(question):
    """Answer a spoken request with OpenJarvis; returns text to speak."""
    try:
        from assistant.jarvis_tools import JARVIS_TOOLS

        jarvis = _get_jarvis()
        prompt = SYSTEM_STYLE + question

        pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        future = pool.submit(
            jarvis.ask,
            prompt,
            agent=config.OPENJARVIS_AGENT,
            tools=JARVIS_TOOLS + list(config.OPENJARVIS_EXTRA_TOOLS),
        )
        pool.shutdown(wait=False)
        reply = _clean_for_speech(future.result(timeout=config.OPENJARVIS_TIMEOUT))
        if reply:
            return reply
    except concurrent.futures.TimeoutError:
        print("[OpenJarvis] timed out")
        return "Sorry, that took too long. Please try again."
    except Exception as e:
        print(f"[OpenJarvis] error: {e}")
        if _engine_label and _engine_label.startswith("local"):
            return "Sorry, my local brain had a problem answering that."

    # Fallback: the original JARVIS OpenAI brain.
    from assistant.ai import ask_ai
    return _clean_for_speech(ask_ai(question))


def close():
    global _jarvis
    if _jarvis is not None:
        try:
            _jarvis.close()
        except Exception:
            pass
        _jarvis = None
