"""
CLI Input/Output Utilities
Handles CLI animations, delays, and user interactions
Python Version: 3.11+
"""

import time
import sys
from typing import Optional
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings


def print_slow(text: str, delay: float = 0.03):
    """
    Print text with typewriter effect
    
    Args:
        text: Text to print
        delay: Delay between characters in seconds
    """
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)
    print()  # Newline at end


def print_with_delay(text: str, delay: float = 1.0):
    """
    Print text and wait
    
    Args:
        text: Text to print
        delay: Delay after printing in seconds
    """
    print(text)
    time.sleep(delay)


def simulate_ringing():
    """Simulate phone ringing animation"""
    print("\n" + "="*60)
    print("📞 INCOMING CALL")
    print("="*60 + "\n")
    
    rings = int(settings.RINGING_DURATION / settings.RINGING_INTERVAL)
    
    for i in range(rings):
        print("🔔 Ringing...")
        time.sleep(settings.RINGING_INTERVAL)
    
    print()


def print_ai_speaking(text: str):
    """
    Print AI's speech with speaker icon and slight delay
    
    Args:
        text: AI's response text
    """
    print(f"\n🤖 Titan AI: {text}")
    # Simulate speech duration (rough estimate: 150 words per minute)
    words = len(text.split())
    speech_duration = (words / 150) * 60  # Convert to seconds
    time.sleep(min(speech_duration, 3))  # Cap at 3 seconds for UX


def print_caller_speaking(text: str, caller_name: str = "Caller"):
    """
    Print caller's speech
    
    Args:
        text: Caller's speech text
        caller_name: Name of the caller
    """
    print(f"\n👤 {caller_name}: {text}")


def get_user_input(prompt: str = "") -> str:
    """
    Get user input with optional prompt
    
    Args:
        prompt: Prompt message
        
    Returns:
        User's input text
    """
    if prompt:
        return input(f"\n{prompt}: ").strip()
    return input().strip()


def get_phone_number() -> str:
    """
    Get phone number from user with validation
    
    Returns:
        Validated phone number
    """
    while True:
        print("\n" + "="*60)
        phone = input("📱 Enter incoming call number (e.g., +919876543210): ").strip()
        print("="*60)
        
        if not phone:
            print("❌ Phone number cannot be empty!")
            continue
        
        # Basic validation
        if len(phone) < 10:
            print("❌ Phone number too short!")
            continue
        
        # Add + prefix if missing
        if not phone.startswith("+"):
            phone = "+" + phone
        
        return phone


def print_section_header(title: str):
    """
    Print a formatted section header
    
    Args:
        title: Section title
    """
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60 + "\n")


def print_thinking():
    """Show AI thinking animation"""
    sys.stdout.write("🤔 Thinking")
    for _ in range(3):
        sys.stdout.write(".")
        sys.stdout.flush()
        time.sleep(0.3)
    print()


def print_listening():
    """Show AI listening animation"""
    print("🎤 Listening...")


def print_processing():
    """Show processing animation"""
    animations = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    
    sys.stdout.write("⚙️  Processing ")
    for _ in range(15):
        for frame in animations:
            sys.stdout.write(f"\r⚙️  Processing {frame}")
            sys.stdout.flush()
            time.sleep(0.1)
    sys.stdout.write("\r⚙️  Processing ✓\n")


def clear_screen():
    """Clear the terminal screen"""
    import os
    os.system('cls' if os.name == 'nt' else 'clear')


def print_banner():
    """Print Titan AI banner"""
    banner = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║     ████████╗██╗████████╗ █████╗ ███╗   ██╗            ║
║     ╚══██╔══╝██║╚══██╔══╝██╔══██╗████╗  ██║            ║
║        ██║   ██║   ██║   ███████║██╔██╗ ██║            ║
║        ██║   ██║   ██║   ██╔══██║██║╚██╗██║            ║
║        ██║   ██║   ██║   ██║  ██║██║ ╚████║            ║
║        ╚═╝   ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝            ║
║                                                          ║
║              Om's Personal AI Assistant                  ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_call_ended():
    """Print call ended message"""
    print("\n" + "="*60)
    print("📞 CALL ENDED")
    print("="*60 + "\n")
    time.sleep(1)


def confirm_action(message: str) -> bool:
    """
    Ask user to confirm an action
    
    Args:
        message: Confirmation message
        
    Returns:
        True if confirmed, False otherwise
    """
    response = input(f"\n{message} (yes/no): ").strip().lower()
    return response in ['yes', 'y', 'yeah', 'yep']


def print_error(message: str):
    """
    Print error message
    
    Args:
        message: Error message
    """
    print(f"\n❌ ERROR: {message}\n")


def print_success(message: str):
    """
    Print success message
    
    Args:
        message: Success message
    """
    print(f"\n✅ {message}\n")


def print_warning(message: str):
    """
    Print warning message
    
    Args:
        message: Warning message
    """
    print(f"\n⚠️  {message}\n")


def print_info(message: str):
    """
    Print info message
    
    Args:
        message: Info message
    """
    print(f"\nℹ️  {message}\n")


def simulate_transfer():
    """Simulate call transfer animation"""
    print_with_delay("\n🔄 Transferring call to Om's AI...", 1.0)
    print_processing()


def wait_for_continue():
    """Wait for user to press Enter"""
    input("\nPress Enter to continue...")


# ==================== TEST FUNCTIONS ====================
if __name__ == "__main__":
    print("🧪 Testing CLI I/O Utilities...\n")
    
    # Test 1: Banner
    print("Test 1: Print banner")
    print_banner()
    time.sleep(1)
    
    # Test 2: Section headers
    print("\nTest 2: Section headers")
    print_section_header("INCOMING CALL")
    
    # Test 3: Ringing animation
    print("\nTest 3: Ringing animation (5 seconds)")
    print("(Starting ringing simulation...)")
    time.sleep(1)
    simulate_ringing()
    
    # Test 4: Transfer animation
    print("\nTest 4: Transfer animation")
    simulate_transfer()
    
    # Test 5: AI speaking
    print("\nTest 5: AI speaking")
    print_ai_speaking("Hello! You are speaking with Om's personal assistant.")
    
    # Test 6: Caller speaking
    print("\nTest 6: Caller speaking")
    print_caller_speaking("Hi, I need to speak with Om urgently.", "Krishna")
    
    # Test 7: Animations
    print("\nTest 7: Various animations")
    print_listening()
    time.sleep(1)
    print_thinking()
    time.sleep(1)
    
    # Test 8: Messages
    print("\nTest 8: Status messages")
    print_success("Call connected successfully!")
    print_info("Detecting caller intent...")
    print_warning("Om is currently busy")
    print_error("Connection failed (this is just a test)")
    
    # Test 9: Slow typing effect
    print("\nTest 9: Typewriter effect")
    print_slow("This text appears with a typewriter effect...", 0.05)
    
    # Test 10: Call ended
    print("\nTest 10: Call ended")
    print_call_ended()
    
    print("✅ All I/O tests completed!")
    print("\nNote: Interactive tests (phone number input, confirmations)")
    print("      are skipped in automated testing.")