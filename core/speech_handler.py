"""
Speech Handler
Manages Speech-to-Text (STT) and Text-to-Speech (TTS)
Python Version: 3.11+
"""

import speech_recognition as sr
import pyttsx3
from typing import Optional
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings
from utils.io import print_listening, print_error, print_warning, print_info


class SpeechHandler:
    """Handles all speech input/output operations"""
    
    def __init__(self):
        # Initialize Speech Recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Configure recognizer for better detection
        self.recognizer.energy_threshold = 300  # Adjust for ambient noise
        self.recognizer.dynamic_energy_threshold = True  # Auto-adjust
        self.recognizer.pause_threshold = 1.0  # Wait 1 second of silence before considering speech complete
        
        # Initialize Text-to-Speech
        self.tts_engine = pyttsx3.init()
        self._configure_tts()
        
        # Adjust for ambient noise on startup
        self._calibrate_microphone()
        
        print("✅ Speech handler initialized")
    
    def _configure_tts(self):
        """Configure TTS engine for JARVIS-like voice"""
        # Get all available voices
        voices = self.tts_engine.getProperty('voices')
        
        # JARVIS voice characteristics:
        # - Deep male voice
        # - Slower, measured speech rate (like JARVIS)
        # - British accent if available
        
        jarvis_voice = None
        male_voice = None
        
        # Search for best JARVIS-like voice
        for voice in voices:
            voice_name = voice.name.lower()
            
            # Priority 1: British male voices
            if any(keyword in voice_name for keyword in ['daniel', 'british', 'uk', 'oliver']):
                if 'male' in voice_name or voice.gender == 'male':
                    jarvis_voice = voice.id
                    print(f"🎙️  Found JARVIS-like voice: {voice.name}")
                    break
            
            # Priority 2: Any deep/mature male voice
            if not male_voice:
                if 'male' in voice_name or voice.gender == 'male':
                    if any(keyword in voice_name for keyword in ['david', 'alex', 'tom', 'male']):
                        male_voice = voice.id
        
        # Set voice (prefer JARVIS-like, fallback to male, then first voice)
        if jarvis_voice:
            self.tts_engine.setProperty('voice', jarvis_voice)
        elif male_voice:
            self.tts_engine.setProperty('voice', male_voice)
            print(f"🎙️  Using male voice (JARVIS-like tone)")
        elif len(voices) > 0:
            self.tts_engine.setProperty('voice', voices[0].id)
            print(f"⚠️  Default voice selected")
        
        # JARVIS-specific settings
        # Slower speech rate for that measured, intelligent tone
        self.tts_engine.setProperty('rate', 160)  # Slower than default (JARVIS speaks deliberately)
        
        # Full volume for authority
        self.tts_engine.setProperty('volume', 1.0)
    
    def _calibrate_microphone(self):
        """Calibrate microphone for ambient noise"""
        print_info("Calibrating microphone for ambient noise...")
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("✅ Microphone calibrated")
        except Exception as e:
            print_warning(f"Microphone calibration skipped: {e}")
    
    def speak(self, text: str):
        """
        Convert text to speech and play it
        WINDOWS FIX: Reinitialize engine each time to prevent hanging
        
        Args:
            text: Text to speak
        """
        try:
            # Print what AI is saying
            print(f"\n🤖 Titan AI: {text}")
            
            # CRITICAL WINDOWS FIX: Reinitialize engine for EVERY call
            # This prevents the engine from getting stuck
            try:
                self.tts_engine.stop()
                del self.tts_engine
            except:
                pass
            
            # Create fresh engine
            self.tts_engine = pyttsx3.init()
            self._configure_tts()
            
            # Speak the text
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            
            # Clean up immediately
            try:
                self.tts_engine.stop()
            except:
                pass
            
        except Exception as e:
            print_error(f"TTS Error: {e}")
            print("   (Audio output failed, showing text only)")
            
            # Try to recover
            try:
                self.tts_engine = pyttsx3.init()
                self._configure_tts()
            except:
                pass
    
    def listen(self, timeout: int = None, phrase_time_limit: int = None) -> Optional[str]:
        """
        Listen to microphone and convert speech to text
        
        Args:
            timeout: Seconds to wait for speech to start
            phrase_time_limit: Maximum seconds for phrase
            
        Returns:
            Recognized text or None if failed
        """
        timeout = timeout or settings.STT_TIMEOUT
        phrase_time_limit = phrase_time_limit or settings.STT_PHRASE_TIME_LIMIT
        
        try:
            print_listening()
            
            with self.microphone as source:
                # Listen for speech
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
            
            # Recognize speech using Google STT
            print_info("Processing speech...")
            text = self.recognizer.recognize_google(
                audio,
                language=settings.STT_LANGUAGE
            )
            
            # DON'T print here - let caller handle printing
            return text
            
        except sr.WaitTimeoutError:
            print_warning("No speech detected. Please try again.")
            return None
            
        except sr.UnknownValueError:
            print_warning("Could not understand audio. Please speak clearly.")
            return None
            
        except sr.RequestError as e:
            print_error(f"Speech recognition service error: {e}")
            return None
            
        except Exception as e:
            print_error(f"Unexpected error: {e}")
            return None
    
    def listen_with_retry(self, max_retries: int = 3) -> Optional[str]:
        """
        Listen with automatic retries
        
        Args:
            max_retries: Maximum number of retry attempts
            
        Returns:
            Recognized text or None if all attempts fail
        """
        for attempt in range(max_retries):
            result = self.listen()
            if result:
                return result
            
            if attempt < max_retries - 1:
                print_info(f"Retry {attempt + 1}/{max_retries - 1}")
        
        print_error("Maximum retries reached. Unable to capture speech.")
        return None
    
    def get_yes_no_response(self) -> bool:
        """
        Listen for yes/no response
        
        Returns:
            True for yes, False for no
        """
        yes_keywords = ['yes', 'yeah', 'yep', 'sure', 'okay', 'ok', 'definitely', 'correct']
        no_keywords = ['no', 'nope', 'nah', 'not', 'never']
        
        response = self.listen_with_retry(max_retries=2)
        
        if not response:
            return False
        
        response_lower = response.lower()
        
        # Check for yes
        if any(word in response_lower for word in yes_keywords):
            return True
        
        # Check for no
        if any(word in response_lower for word in no_keywords):
            return False
        
        # If unclear, ask again
        self.speak("I didn't catch that. Please say yes or no.")
        return self.get_yes_no_response()
    
    def simulate_mode(self, enabled: bool = True):
        """
        Enable/disable simulation mode (text input instead of voice)
        Useful for testing without microphone
        
        Args:
            enabled: True to enable text simulation
        """
        self.simulation_mode = enabled
        if enabled:
            print_info("🎮 SIMULATION MODE: Using text input instead of voice")
    
    def listen_simulate(self) -> Optional[str]:
        """Listen in simulation mode (text input)"""
        try:
            text = input("\n👤 Caller (type message): ").strip()
            if text:
                return text
            return None
        except KeyboardInterrupt:
            return None
    
    def speak_and_listen(self, question: str) -> Optional[str]:
        """
        Speak a question and wait for response
        
        Args:
            question: Question to ask
            
        Returns:
            Caller's response text
        """
        self.speak(question)
        return self.listen_with_retry()
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.tts_engine.stop()
        except:
            pass
        
        try:
            # Force garbage collection of TTS engine
            del self.tts_engine
            self.tts_engine = None
        except:
            pass
        
        print("✅ Speech handler cleaned up")


# ==================== TEST FUNCTIONS ====================
def test_tts():
    """Test Text-to-Speech with JARVIS-like voice"""
    print("\n🧪 Test 1: JARVIS Voice Test")
    print("="*60)
    
    handler = SpeechHandler()
    
    # List available voices
    print("\n📋 Available voices on your system:")
    voices = handler.tts_engine.getProperty('voices')
    for i, voice in enumerate(voices):
        print(f"   {i+1}. {voice.name} (ID: {voice.id[:50]}...)")
    
    print("\n🎙️  Testing JARVIS-like voice with these phrases:\n")
    
    test_phrases = [
        "Good evening, sir. You are speaking with Om's personal assistant.",
        "How may I be of service today?",
        "I shall inform Mr. Om of your message immediately.",
        "Is there anything else I can assist you with, sir?"
    ]
    
    for i, phrase in enumerate(test_phrases, 1):
        print(f"\n[{i}/{len(test_phrases)}] Speaking...")
        handler.speak(phrase)
    
    handler.cleanup()
    
    print("\n✅ JARVIS voice test complete!")
    print("\nℹ️  If the voice doesn't sound like JARVIS:")
    print("   On Windows: Install 'Microsoft David' or 'Microsoft Mark' voices")
    print("   On Mac: Use 'Daniel (UK)' or 'Alex' voices in System Preferences")
    print("   On Linux: Install 'espeak' with British voices")


def test_stt_simulation():
    """Test Speech-to-Text in simulation mode"""
    print("\n🧪 Test 2: Speech-to-Text (Simulation Mode)")
    print("="*60)
    
    handler = SpeechHandler()
    handler.simulation_mode = True
    
    print("\nSimulation mode: Type your message instead of speaking")
    
    # Test 1: Simple input
    print("\nTest: Basic input")
    response = handler.listen_simulate()
    print(f"Captured: {response}")
    
    handler.cleanup()


def test_conversation_simulation():
    """Test a simple conversation in simulation mode"""
    print("\n🧪 Test 3: Conversation Flow (Simulation)")
    print("="*60)
    
    handler = SpeechHandler()
    handler.simulation_mode = True
    
    # AI asks question
    handler.speak("Hello! May I know your name?")
    
    # Get response
    name = handler.listen_simulate()
    
    # AI responds
    handler.speak(f"Nice to meet you, {name}!")
    
    handler.cleanup()


if __name__ == "__main__":
    print("🧪 Testing Speech Handler...\n")
    print("="*60)
    print("IMPORTANT: These tests will use your microphone and speakers")
    print("="*60)
    
    import sys
    
    # Check if running with --sim flag for simulation mode
    simulation_mode = "--sim" in sys.argv
    
    if simulation_mode:
        print("\n✅ Running in SIMULATION mode (text input)")
        print("   Use this mode if you don't have a microphone\n")
        test_conversation_simulation()
    else:
        print("\n⚠️  Running in VOICE mode (requires microphone)")
        print("   To run in simulation mode, use: python core/speech_handler.py --sim\n")
        
        response = input("Continue with voice tests? (yes/no): ").strip().lower()
        
        if response in ['yes', 'y']:
            print("\n🎤 Starting voice tests...")
            print("   Speak clearly when prompted\n")
            
            # Test TTS
            test_tts()
            
            # Ask if user wants to test STT
            response = input("\nTest microphone input? (yes/no): ").strip().lower()
            if response in ['yes', 'y']:
                print("\n🎤 Testing microphone...")
                handler = SpeechHandler()
                
                handler.speak("Please say something after the beep")
                result = handler.listen()
                
                if result:
                    print(f"\n✅ Successfully captured: '{result}'")
                else:
                    print("\n❌ Failed to capture speech")
                
                handler.cleanup()
        else:
            print("\n✅ Voice tests skipped")
            print("   Run with --sim flag for text-based testing")
    
    print("\n✅ All tests completed!")
    print("\nTips:")
    print("  - Make sure your microphone is working")
    print("  - Speak clearly and at normal volume")
    print("  - Reduce background noise for better recognition")
    print("  - Use --sim flag to test without microphone")