"""
Debug Voice Issues
Tests TTS to confirm AI is actually speaking
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

def test_tts_working():
    """Test if Text-to-Speech is actually working"""
    print("="*60)
    print("TESTING: Is TTS Actually Speaking?")
    print("="*60)
    print()
    
    from core.speech_handler import SpeechHandler
    
    handler = SpeechHandler()
    
    test_phrases = [
        "Hello, this is Titan.",
        "He's driving right now.",
        "Is this urgent?",
        "Got it. Who's calling?"
    ]
    
    print("🔊 You should HEAR these spoken out loud:\n")
    
    for i, phrase in enumerate(test_phrases, 1):
        print(f"\n[Test {i}/{len(test_phrases)}]")
        print(f"Speaking: '{phrase}'")
        print("🔊 Listen for audio...")
        
        handler.speak(phrase)
        
        response = input("Did you HEAR that spoken? (yes/no): ").strip().lower()
        if response not in ['yes', 'y']:
            print("❌ TTS NOT WORKING!")
            print("\nTroubleshooting:")
            print("1. Check your speaker volume")
            print("2. Check system audio settings")
            print("3. Try: pip install --upgrade pyttsx3")
            print("4. On Linux, install: sudo apt-get install espeak")
            return False
    
    print("\n✅ TTS is working correctly!")
    handler.cleanup()
    return True


def test_microphone():
    """Test microphone input"""
    print("\n" + "="*60)
    print("TESTING: Microphone Input")
    print("="*60)
    print()
    
    from core.speech_handler import SpeechHandler
    
    handler = SpeechHandler()
    
    print("🎤 Say something when you see 'Listening...'\n")
    
    result = handler.listen()
    
    if result:
        print(f"\n✅ Captured: '{result}'")
        print(f"   Length: {len(result.split())} words")
        return True
    else:
        print("\n❌ Failed to capture speech")
        print("\nTroubleshooting:")
        print("1. Check microphone is connected")
        print("2. Check system audio input settings")
        print("3. Speak louder or closer to mic")
        print("4. Reduce background noise")
        return False


def test_full_conversation_flow():
    """Test a simple conversation"""
    print("\n" + "="*60)
    print("TESTING: Full Conversation (2 exchanges)")
    print("="*60)
    print()
    
    from core.speech_handler import SpeechHandler
    
    handler = SpeechHandler()
    
    # AI speaks
    print("\n[AI Speaking]")
    handler.speak("Hello, this is Titan. Who's calling?")
    
    # User responds
    print("\n[Your Turn - Speak now]")
    response1 = handler.listen()
    
    if not response1:
        print("❌ No response captured")
        return False
    
    print(f"✅ You said: '{response1}'")
    
    # AI responds
    print("\n[AI Speaking]")
    handler.speak("Got it. Is this urgent?")
    
    # User responds again
    print("\n[Your Turn - Speak now]")
    response2 = handler.listen()
    
    if not response2:
        print("❌ No response captured")
        return False
    
    print(f"✅ You said: '{response2}'")
    
    print("\n✅ Full conversation test completed!")
    handler.cleanup()
    return True


if __name__ == "__main__":
    print("\n🔍 TITAN AI - VOICE DEBUGGING TOOL")
    print("="*60)
    print("This will help diagnose voice issues")
    print("="*60)
    
    # Test 1: TTS
    print("\n[TEST 1 OF 3: Text-to-Speech]")
    tts_ok = test_tts_working()
    
    if not tts_ok:
        print("\n❌ Fix TTS issues before proceeding")
        sys.exit(1)
    
    # Test 2: Microphone
    print("\n[TEST 2 OF 3: Microphone]")
    mic_ok = test_microphone()
    
    if not mic_ok:
        print("\n⚠️  Microphone issues detected")
        cont = input("Continue anyway? (yes/no): ").strip().lower()
        if cont not in ['yes', 'y']:
            sys.exit(1)
    
    # Test 3: Full flow
    print("\n[TEST 3 OF 3: Full Conversation]")
    flow_ok = test_full_conversation_flow()
    
    # Summary
    print("\n" + "="*60)
    print("DIAGNOSTIC SUMMARY")
    print("="*60)
    print(f"Text-to-Speech: {'✅ Working' if tts_ok else '❌ Not working'}")
    print(f"Microphone:     {'✅ Working' if mic_ok else '❌ Not working'}")
    print(f"Conversation:   {'✅ Working' if flow_ok else '❌ Not working'}")
    print("="*60)
    
    if tts_ok and mic_ok and flow_ok:
        print("\n🎉 ALL SYSTEMS WORKING!")
        print("You can now run: python main.py")
    else:
        print("\n⚠️  ISSUES DETECTED - Fix above problems first")