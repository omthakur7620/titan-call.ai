"""
Titan AI Configuration
Manages API keys, constants, and system settings
Python Version: 3.11+
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
ROOT_DIR = Path(__file__).parent.parent

# ==================== API CONFIGURATION ====================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "❌ GROQ_API_KEY not found!\n"
        "Please set it in your environment:\n"
        "  export GROQ_API_KEY='your_api_key_here'\n"
        "Or create a .env file in the project root with:\n"
        "  GROQ_API_KEY=your_api_key_here"
    )

# Groq Model Configuration
GROQ_MODEL = "llama-3.3-70b-versatile"  # Fast and intelligent
GROQ_TEMPERATURE = 0.7
GROQ_MAX_TOKENS = 500

# ==================== AUDIO CONFIGURATION ====================
# Speech Recognition
STT_ENGINE = "google"  # Options: "google", "groq_whisper"
STT_LANGUAGE = "en-IN"  # Indian English
STT_TIMEOUT = 10  # seconds to wait for speech to START (was 8, now 10)
STT_PHRASE_TIME_LIMIT = 20  # max speech duration - lets caller finish (was 15, now 20)

# Text-to-Speech
TTS_ENGINE = "pyttsx3"  # Offline TTS (fast)
TTS_RATE = 160  # Words per minute (JARVIS speaks deliberately and measured)
TTS_VOLUME = 1.0  # 0.0 to 1.0 (full volume for authority)
TTS_VOICE_GENDER = "male"  # JARVIS-like deep male voice

# ==================== CALL CONFIGURATION ====================
RINGING_DURATION = 5  # seconds
RINGING_INTERVAL = 1.5  # seconds between rings

# Om's Owner Name
OWNER_NAME = "Om"

# ==================== DATABASE CONFIGURATION ====================
CALLERS_DB_PATH = ROOT_DIR / "data" / "callers.json"

# Caller relationship types (for tone adjustment)
RELATIONSHIP_TYPES = {
    "close_friend": "very_friendly",
    "friend": "friendly", 
    "family": "very_friendly",
    "business_partner": "professional_friendly",
    "colleague": "professional",
    "client": "professional",
    "vendor": "professional",
    "unknown": "polite_professional"
}

# ==================== STATUS MESSAGES ====================
STATUS_RESPONSES = {
    "AVAILABLE": f"{OWNER_NAME} sir is available right now.",
    "BUSY": f"{OWNER_NAME} sir is busy right now.",
    "DRIVING": f"{OWNER_NAME} sir is driving right now.",
    "IN_MEETING": f"{OWNER_NAME} sir is in a meeting right now."
}

# ==================== AI PROMPTS ====================
SYSTEM_PROMPT_KNOWN = f"""You are Titan AI, {OWNER_NAME}'s warm and friendly personal assistant.

CALLER CONTEXT (use this to personalize):
{{caller_context}}

Your responsibilities:
1. Greet warmly using their name and reference past interactions
2. Show you remember them (mention last conversation if relevant)
3. Be friendly but professional - match their relationship level
4. Assess urgency naturally in conversation
5. Collect messages for {OWNER_NAME}

Response guidelines:
- Keep responses conversational and under 30 words
- Use their name occasionally
- Reference their background/interests when natural
- Ask one question at a time
- Be genuinely warm for close friends, professional for business contacts
- Never make promises on {OWNER_NAME}'s behalf

You must determine:
- URGENCY: HIGH or LOW
- MESSAGE: What they want to tell {OWNER_NAME}
"""

SYSTEM_PROMPT_UNKNOWN = f"""You are Titan AI, {OWNER_NAME}'s professional personal assistant.

This is an UNKNOWN caller. Your responsibilities:
1. Greet professionally and politely
2. Ask for their name and where they're calling from
3. Assess urgency of the call
4. Collect their message for {OWNER_NAME}
5. Gather enough info to save them as a known contact

Response guidelines:
- Keep responses under 30 words
- Be polite and professional (not overly friendly yet)
- Ask one question at a time
- Collect: name, location/company, and purpose of call
- Never make promises on {OWNER_NAME}'s behalf

You must determine:
- CALLER NAME
- CALLER LOCATION/COMPANY
- URGENCY: HIGH or LOW
- MESSAGE: What they want to tell {OWNER_NAME}
"""

# ==================== URGENCY DETECTION ====================
URGENCY_KEYWORDS = [
    "urgent", "urgently", "important", "asap", "emergency",
    "critical", "immediately", "right now", "need to talk",
    "must speak", "pressing", "crucial", "serious"
]

# ==================== LOGGING ====================
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
ENABLE_CALL_RECORDING = False  # Save audio files

# ==================== VALIDATION ====================
def validate_dependencies():
    """Validate that all required dependencies are installed"""
    missing = []
    
    try:
        import groq
    except ImportError:
        missing.append("groq")
    
    try:
        import speech_recognition
    except ImportError:
        missing.append("SpeechRecognition")
    
    try:
        import pyttsx3
    except ImportError:
        missing.append("pyttsx3")
    
    if missing:
        raise ImportError(
            f"❌ Missing dependencies: {', '.join(missing)}\n"
            f"Install with: pip install {' '.join(missing)}"
        )
    
    print("✅ All dependencies validated")
    return True


# ==================== INITIALIZATION ====================
def initialize():
    """Initialize configuration and validate setup"""
    print("🔧 Initializing Titan AI Configuration...")
    print(f"📁 Project Root: {ROOT_DIR}")
    print(f"🤖 Groq Model: {GROQ_MODEL}")
    print(f"🎤 STT Engine: {STT_ENGINE}")
    print(f"🔊 TTS Engine: {TTS_ENGINE}")
    print(f"📞 Owner: {OWNER_NAME}")
    
    # Create data directory if it doesn't exist
    data_dir = ROOT_DIR / "data"
    data_dir.mkdir(exist_ok=True)
    
    # Validate dependencies
    validate_dependencies()
    
    print("✅ Configuration loaded successfully\n")


if __name__ == "__main__":
    # Test configuration
    initialize()
    print(f"\n🔑 Groq API Key: {'*' * 10}{GROQ_API_KEY[-4:]}")
    print(f"📊 Status Responses: {len(STATUS_RESPONSES)} configured")