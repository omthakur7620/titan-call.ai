"""
JARVIS Voice Selector
Test and select the best JARVIS-like voice on your system
Python Version: 3.11+
"""

import pyttsx3


def list_all_voices():
    """List all available voices on the system"""
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    
    print("\n" + "="*80)
    print("🎙️  AVAILABLE VOICES ON YOUR SYSTEM")
    print("="*80 + "\n")
    
    for i, voice in enumerate(voices):
        print(f"Index: {i}")
        print(f"  Name: {voice.name}")
        print(f"  ID: {voice.id}")
        print(f"  Languages: {voice.languages}")
        print(f"  Gender: {voice.gender if hasattr(voice, 'gender') else 'Unknown'}")
        print(f"  Age: {voice.age if hasattr(voice, 'age') else 'Unknown'}")
        print("-" * 80)
    
    engine.stop()
    return voices


def test_voice(voice_id, rate=160):
    """Test a specific voice with JARVIS-style phrases"""
    engine = pyttsx3.init()
    
    try:
        engine.setProperty('voice', voice_id)
        engine.setProperty('rate', rate)
        engine.setProperty('volume', 1.0)
        
        test_phrases = [
            "Good evening, sir.",
            "I am at your service.",
            "Shall I inform Mr. Om of your call?"
        ]
        
        for phrase in test_phrases:
            print(f"   Speaking: {phrase}")
            engine.say(phrase)
            engine.runAndWait()
        
        engine.stop()
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        engine.stop()
        return False


def find_best_jarvis_voice(voices):
    """Automatically find the best JARVIS-like voice"""
    print("\n" + "="*80)
    print("🔍 SEARCHING FOR BEST JARVIS-LIKE VOICE...")
    print("="*80 + "\n")
    
    # Priority keywords for JARVIS-like voices
    priority_keywords = [
        # Best options (British male)
        ['daniel', 'british'],
        ['oliver', 'uk'],
        ['david', 'desktop'],
        # Good options (Deep male)
        ['mark', 'male'],
        ['alex', 'male'],
        ['tom', 'male'],
        # Acceptable options
        ['male'],
    ]
    
    for priority in priority_keywords:
        for voice in voices:
            voice_name = voice.name.lower()
            
            if all(keyword in voice_name for keyword in priority):
                print(f"✅ Found potential JARVIS voice: {voice.name}")
                print(f"   ID: {voice.id}\n")
                return voice
    
    # If no match, return first voice
    print("⚠️  No ideal JARVIS voice found. Using first available voice.")
    return voices[0] if voices else None


def interactive_test():
    """Interactive voice testing"""
    voices = list_all_voices()
    
    if not voices:
        print("❌ No voices found on your system!")
        return
    
    # Find best JARVIS voice automatically
    best_voice = find_best_jarvis_voice(voices)
    
    if best_voice:
        print("\n🎤 Testing recommended JARVIS voice:")
        print(f"   {best_voice.name}\n")
        test_voice(best_voice.id)
    
    # Interactive testing
    while True:
        print("\n" + "="*80)
        print("OPTIONS:")
        print("  1. Test a specific voice by index")
        print("  2. Test all male voices")
        print("  3. Show voice list again")
        print("  4. Exit")
        print("="*80)
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == "1":
            try:
                index = int(input(f"Enter voice index (0-{len(voices)-1}): "))
                if 0 <= index < len(voices):
                    voice = voices[index]
                    print(f"\n🎤 Testing: {voice.name}")
                    test_voice(voice.id)
                else:
                    print("❌ Invalid index!")
            except ValueError:
                print("❌ Please enter a number!")
        
        elif choice == "2":
            print("\n🎤 Testing all male voices...\n")
            for i, voice in enumerate(voices):
                voice_name = voice.name.lower()
                if 'male' in voice_name or (hasattr(voice, 'gender') and voice.gender == 'male'):
                    print(f"\n[{i}] Testing: {voice.name}")
                    test_voice(voice.id)
                    
                    cont = input("\nContinue to next? (yes/no): ").strip().lower()
                    if cont not in ['yes', 'y']:
                        break
        
        elif choice == "3":
            list_all_voices()
        
        elif choice == "4":
            print("\n✅ Exiting voice selector")
            break
        
        else:
            print("❌ Invalid choice!")


def save_preferred_voice():
    """Save preferred voice ID to config"""
    voices = list_all_voices()
    
    print("\n" + "="*80)
    choice = input("Enter the INDEX of your preferred JARVIS voice: ").strip()
    
    try:
        index = int(choice)
        if 0 <= index < len(voices):
            voice = voices[index]
            
            print(f"\n✅ Selected: {voice.name}")
            print(f"   Voice ID: {voice.id}\n")
            
            print("To use this voice, add this to your config/settings.py:")
            print(f'\nJARVIS_VOICE_ID = "{voice.id}"')
            print("\nThen in speech_handler.py, set:")
            print("self.tts_engine.setProperty('voice', settings.JARVIS_VOICE_ID)")
        else:
            print("❌ Invalid index!")
    except ValueError:
        print("❌ Please enter a number!")


if __name__ == "__main__":
    print("\n" + "="*80)
    print("🎙️  JARVIS VOICE SELECTOR FOR TITAN AI")
    print("="*80)
    print("\nThis tool helps you find the best JARVIS-like voice on your system.")
    print("Listen to different voices and choose the one that sounds most like JARVIS.\n")
    
    try:
        interactive_test()
        
        save_choice = input("\n\nDo you want to save your preferred voice? (yes/no): ").strip().lower()
        if save_choice in ['yes', 'y']:
            save_preferred_voice()
        
    except KeyboardInterrupt:
        print("\n\n✅ Voice selector interrupted by user")
    
    print("\n" + "="*80)
    print("TIPS FOR GETTING JARVIS VOICE:")
    print("="*80)
    print("\n📌 WINDOWS:")
    print("   - Install Microsoft voices from Windows Settings")
    print("   - Best: 'Microsoft David Desktop' or 'Microsoft Mark Desktop'")
    print("   - Go to: Settings > Time & Language > Speech > Manage voices")
    
    print("\n📌 macOS:")
    print("   - Best voices: 'Daniel (UK)' or 'Alex'")
    print("   - Go to: System Preferences > Accessibility > Spoken Content > System Voice")
    print("   - Click 'Customize' to download more voices")
    
    print("\n📌 LINUX:")
    print("   - Install espeak-ng: sudo apt-get install espeak-ng")
    print("   - Or use festival: sudo apt-get install festival")
    print("   - Install MBROLA voices for better quality")
    
    print("\n" + "="*80)
    print("✅ Voice selector completed!")
    print("="*80 + "\n")