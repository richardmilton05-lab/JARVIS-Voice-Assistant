# ==========================================
# JARVIS Configuration
# ==========================================

# Select the speech engine
# Options:
#   "pyttsx3"  -> Offline (basic Windows voice)
#   "edge"     -> Online Microsoft neural voice
#   "piper"    -> Offline high-quality voice (recommended after installation)

VOICE_ENGINE = "pyttsx3"


# Assistant Settings
ASSISTANT_NAME = "Jarvis"
USER_NAME = "Richard"

# Speech Settings
SPEECH_RATE = 170
VOICE_INDEX = 1  # 0 = David, 1 = Zira

# ==========================================
# OpenJarvis (Stanford) Integration
# ==========================================

# Anything JARVIS doesn't recognise as a built-in command is sent
# to an OpenJarvis agent.
USE_OPENJARVIS = True

# "auto"  -> local Ollama if running, else cloud
# "ollama" -> local only, "cloud" -> cloud only
OPENJARVIS_ENGINE = "auto"
OPENJARVIS_LOCAL_MODEL = "qwen3:4b-instruct"  # fast, fits fully on RTX 4050 GPU

# Model context window (tokens). Bigger = more memory, may spill to CPU.
OPENJARVIS_CONTEXT = 8192

# How many recent question/answer pairs JARVIS remembers for follow-ups
OPENJARVIS_MEMORY_TURNS = 6

# Seconds to wait for an answer before giving up (keeps JARVIS responsive)
OPENJARVIS_TIMEOUT = 60
OPENJARVIS_CLOUD_MODEL = "gpt-5-mini"   # uses OPENAI_API_KEY

# Agent with tool use: "orchestrator", "native_react", "operative", ...
OPENJARVIS_AGENT = "orchestrator"

# Extra built-in OpenJarvis tools, in addition to the JARVIS desktop tools.
OPENJARVIS_EXTRA_TOOLS = ["calculator", "web_search", "think"]


# ==========================================
# Interface
# ==========================================

# Show the animated JARVIS orb window
SHOW_UI = True

# Spoken while the AI is working on an answer ("" to disable)
THINKING_PHRASES = ["One moment.", "Let me think.", "Give me a second.", "Working on it."]
