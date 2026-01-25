"""
Titan AI - Main Entry Point
Om's Personal AI Assistant for Call Management
Python Version: 3.11+
"""

import sys
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings
from core.call_flow import CallFlow
from core.status import StatusManager, Status
from utils.io import (
    print_banner, get_phone_number, print_section_header,
    print_info, print_success, print_error, confirm_action,
    clear_screen, print_warning
)


class TitanAISystem:
    """Main Titan AI System"""
    
    def __init__(self):
        self.status_manager = StatusManager()
        self.call_flow = None
        self.simulation_mode = False
        
    def initialize(self):
        """Initialize the system"""
        try:
            # Validate configuration
            settings.initialize()
            
            # Set default status
            self.status_manager.set_status(Status.AVAILABLE)
            
            print_success("Titan AI System initialized successfully!")
            return True
            
        except Exception as e:
            print_error(f"Initialization failed: {e}")
            return False
    
    def configure_status(self):
        """Let user configure Om's current status"""
        print_section_header("CONFIGURE OM'S STATUS")
        
        print("Select Om's current status:")
        print("  1. AVAILABLE - Om is free to take calls")
        print("  2. BUSY - Om is busy with work")
        print("  3. DRIVING - Om is on the road")
        print("  4. IN_MEETING - Om is in a meeting")
        
        choice = input("\nEnter choice (1-4) [default: 1]: ").strip() or "1"
        
        status_map = {
            "1": Status.AVAILABLE,
            "2": Status.BUSY,
            "3": Status.DRIVING,
            "4": Status.IN_MEETING
        }
        
        status = status_map.get(choice, Status.AVAILABLE)
        self.status_manager.set_status(status)
        
        print_success(f"Status set to: {status.value}")
    
    def configure_mode(self):
        """Configure voice or simulation mode"""
        print_section_header("SELECT MODE")
        
        print("Choose operation mode:")
        print("  1. VOICE MODE - Use microphone and speakers (real voice)")
        print("  2. SIMULATION MODE - Type messages (for testing)")
        
        choice = input("\nEnter choice (1-2) [default: 2]: ").strip() or "2"
        
        self.simulation_mode = (choice == "2")
        
        if self.simulation_mode:
            print_info("🎮 Simulation mode enabled - You'll type instead of speaking")
        else:
            print_warning("🎤 Voice mode enabled - Make sure your microphone is working")
    
    def handle_call(self):
        """Handle incoming call"""
        try:
            # Get phone number
            phone_number = get_phone_number()
            
            # Initialize call flow
            self.call_flow = CallFlow(
                self.status_manager,
                simulation_mode=self.simulation_mode
            )
            
            # Process the call
            self.call_flow.handle_incoming_call(phone_number)
            
            # Cleanup
            self.call_flow.cleanup()
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Call interrupted by user")
            if self.call_flow:
                self.call_flow.cleanup()
        except Exception as e:
            print_error(f"Call handling error: {e}")
            if self.call_flow:
                self.call_flow.cleanup()
    
    def show_menu(self):
        """Show main menu"""
        print("\n" + "="*60)
        print("TITAN AI - MAIN MENU")
        print("="*60)
        print("  1. Handle Incoming Call")
        print("  2. Change Om's Status")
        print("  3. Change Mode (Voice/Simulation)")
        print("  4. View Call History")
        print("  5. Exit")
        print("="*60)
        
        return input("\nEnter choice (1-5): ").strip()
    
    def view_call_history(self):
        """View recent call summaries"""
        print_section_header("CALL HISTORY")
        
        summary_dir = Path(settings.ROOT_DIR) / "data" / "call_summaries"
        
        if not summary_dir.exists() or not list(summary_dir.glob("*.json")):
            print_info("No call history found")
            return
        
        # List recent calls
        summaries = sorted(summary_dir.glob("*.json"), reverse=True)[:10]
        
        print(f"Showing last {len(summaries)} calls:\n")
        
        for i, summary_file in enumerate(summaries, 1):
            print(f"{i}. {summary_file.stem}")
        
        choice = input("\nEnter number to view details (or press Enter to go back): ").strip()
        
        if choice.isdigit() and 1 <= int(choice) <= len(summaries):
            import json
            with open(summaries[int(choice)-1]) as f:
                summary = json.load(f)
            
            print("\n" + "="*60)
            print(f"Caller: {summary['caller_name']}")
            print(f"Phone: {summary['phone_number']}")
            print(f"Urgency: {summary['urgency']}")
            print(f"Time: {summary['timestamp']}")
            print(f"Duration: {summary['duration']}")
            print(f"\nMessage: {summary['message']}")
            print("="*60)
    
    def run(self):
        """Main run loop"""
        # Show banner
        clear_screen()
        print_banner()
        
        # Initialize
        if not self.initialize():
            return
        
        # Initial configuration
        self.configure_status()
        self.configure_mode()
        
        # Main loop
        while True:
            try:
                choice = self.show_menu()
                
                if choice == "1":
                    self.handle_call()
                    input("\nPress Enter to continue...")
                
                elif choice == "2":
                    self.configure_status()
                
                elif choice == "3":
                    self.configure_mode()
                
                elif choice == "4":
                    self.view_call_history()
                    input("\nPress Enter to continue...")
                
                elif choice == "5":
                    print("\n")
                    print_success("Thank you for using Titan AI!")
                    print("Goodbye! 👋\n")
                    break
                
                else:
                    print_warning("Invalid choice. Please select 1-5.")
            
            except KeyboardInterrupt:
                print("\n")
                if confirm_action("Are you sure you want to exit?"):
                    print_success("Goodbye! 👋\n")
                    break


def main():
    """Entry point"""
    # Check for command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--help" or sys.argv[1] == "-h":
            print("""
Titan AI - Om's Personal AI Assistant

Usage:
  python main.py              # Start interactive mode
  python main.py --help       # Show this help
  python main.py --version    # Show version

Interactive mode allows you to:
  - Configure Om's status (Available, Busy, Driving, In Meeting)
  - Choose Voice or Simulation mode
  - Handle incoming calls
  - View call history

Environment Variables:
  GROQ_API_KEY    Required - Your Groq API key

For more information, see README.md
            """)
            return
        
        elif sys.argv[1] == "--version" or sys.argv[1] == "-v":
            print(f"Titan AI v1.0.0")
            print(f"Groq Model: {settings.GROQ_MODEL}")
            print(f"Owner: {settings.OWNER_NAME}")
            return
    
    # Run the system
    system = TitanAISystem()
    system.run()


if __name__ == "__main__":
    main()