"""
Call Flow Orchestrator
Manages the complete call lifecycle from ringing to summary
Python Version: 3.11+
"""

from datetime import datetime
from typing import Optional, Dict
import sys
from pathlib import Path

# Add project root to sys.path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from config import settings
from core.status import StatusManager, Status
from core.ai_engine import TitanAI
from core.speech_handler import SpeechHandler
from core.summarizer import CallSummarizer
from utils.persistence import CallerDatabase
from utils.io import (
    simulate_ringing, simulate_transfer, print_ai_speaking,
    print_caller_speaking, print_call_ended, print_section_header,
    print_success, print_info, print_warning
)


class CallFlow:
    """Orchestrates the complete call flow"""
    
    def __init__(self, status_manager: StatusManager, simulation_mode: bool = False):
        self.status_manager = status_manager
        self.caller_db = CallerDatabase()
        self.ai_engine = TitanAI(status_manager, self.caller_db)
        self.speech_handler = SpeechHandler()
        self.summarizer = CallSummarizer()
        self.simulation_mode = simulation_mode
        
        if simulation_mode:
            self.speech_handler.simulation_mode = True
            print_info("🎮 Running in SIMULATION mode (text input)")
        
        # Call tracking
        self.call_start_time = None
        self.call_end_time = None
    
    def handle_incoming_call(self, phone_number: str):
        """
        Handle complete incoming call flow
        
        Args:
            phone_number: Caller's phone number
        """
        self.call_start_time = datetime.now()
        
        # Step 1: Phone rings
        simulate_ringing()
        
        # Step 2: Transfer to AI
        simulate_transfer()
        
        # Step 3: Lookup caller in database
        caller_info = self.caller_db.get_caller(phone_number)
        is_known = caller_info is not None
        
        if is_known:
            print_success(f"Known caller identified: {caller_info['name']}")
        else:
            print_warning("Unknown caller detected")
        
        # Step 4: AI answers and greets
        greeting = self._generate_greeting(caller_info)
        
        # CRITICAL: ALWAYS SPEAK THE GREETING
        self.speech_handler.speak(greeting)
        
        # Step 5: Handle conversation based on caller type
        if is_known:
            call_data = self._handle_known_caller(phone_number, caller_info)
        else:
            call_data = self._handle_unknown_caller(phone_number)
        
        # Step 6: End call
        self.call_end_time = datetime.now()
        self._end_call(call_data)
        
        # Step 7: Generate and display summary
        self._generate_summary(call_data)
    
    def _generate_greeting(self, caller_info: Optional[Dict]) -> str:
        """Generate appropriate greeting"""
        greeting = self.ai_engine.generate_greeting(
            caller_info,
            self.status_manager.get_status()
        )
        return greeting
    
    def _handle_known_caller(self, phone_number: str, caller_info: Dict) -> Dict:
        """
        Handle natural conversation with known caller
        
        Args:
            phone_number: Caller's phone number
            caller_info: Caller information from database
            
        Returns:
            Call data dictionary
        """
        print_section_header(f"CONVERSATION WITH {caller_info['name'].upper()}")
        
        caller_name = caller_info['name']
        self.ai_engine.set_caller_info(caller_info)
        
        # Have natural conversation
        conversation_continues = True
        turn_count = 0
        max_turns = 10  # Prevent infinite loops
        
        while conversation_continues and turn_count < max_turns:
            turn_count += 1
            
            # Listen to caller
            caller_response = self._listen_to_caller(caller_name)
            if not caller_response:
                break
            
            # Check if caller wants to end
            if self.ai_engine.should_end_call(caller_response):
                break
            
            # Get AI's natural response
            ai_response = self.ai_engine.get_ai_response(caller_response)
            self.speech_handler.speak(ai_response)
        
        # Analyze the entire conversation
        analysis = self.ai_engine.analyze_conversation_intent()
        
        # Prepare call data
        call_data = {
            "phone_number": phone_number,
            "caller_name": caller_name,
            "urgency": analysis.get("urgency", "LOW"),
            "status": self.status_manager.get_status().value,
            "message": analysis.get("main_message", "Conversation logged"),
            "relationship": caller_info.get('relationship', 'unknown'),
            "is_known_caller": True,
            "conversation_summary": analysis.get("caller_intent", "Casual conversation"),
            "additional_notes": [],
            "start_time": self.call_start_time,
            "end_time": None
        }
        
        # Update caller's last call info
        self.caller_db.update_last_call(
            phone_number,
            call_data["conversation_summary"],
            call_data["urgency"]
        )
        
        # Store analysis for closing message
        self.ai_engine.call_data = call_data
        
        return call_data
    
    def _handle_unknown_caller(self, phone_number: str) -> Dict:
        """
        Handle natural conversation with unknown caller
        
        Args:
            phone_number: Caller's phone number
            
        Returns:
            Call data dictionary
        """
        print_section_header("CONVERSATION WITH UNKNOWN CALLER")
        
        # Set caller info as None for AI context
        self.ai_engine.set_caller_info(None)
        
        # Have natural conversation to collect info
        conversation_continues = True
        turn_count = 0
        max_turns = 10
        caller_name = "Caller"
        
        while conversation_continues and turn_count < max_turns:
            turn_count += 1
            
            # Listen to caller
            caller_response = self._listen_to_caller(caller_name)
            if not caller_response:
                # If failed to capture speech, end gracefully
                break
            
            # Check if caller wants to end
            if self.ai_engine.should_end_call(caller_response):
                break
            
            # Get AI's natural response
            ai_response = self.ai_engine.get_ai_response(caller_response)
            
            # CRITICAL: ALWAYS SPEAK THE RESPONSE
            self.speech_handler.speak(ai_response)
            
            # Try to extract name on first response
            if turn_count == 1:
                name, location = self.ai_engine.extract_caller_info(caller_response)
                if name:
                    caller_name = name
                    print_success(f"Caller identified: {caller_name}")
        
        # Analyze the entire conversation
        analysis = self.ai_engine.analyze_conversation_intent()
        
        # If we still don't have a name, try extracting from full conversation
        if caller_name == "Caller":
            for msg in self.ai_engine.conversation_history:
                if msg['role'] == 'user':
                    name, location = self.ai_engine.extract_caller_info(msg['content'])
                    if name:
                        caller_name = name
                        break
        
        # Add caller to database
        location_info = ""
        for msg in self.ai_engine.conversation_history:
            if msg['role'] == 'user' and ('from' in msg['content'].lower() or 'company' in msg['content'].lower()):
                _, location_info = self.ai_engine.extract_caller_info(msg['content'])
                break
        
        self.caller_db.add_caller(
            phone_number=phone_number,
            name=caller_name,
            location=location_info or "Unknown",
            company="",
            relationship="unknown",
            background=f"First contact. {analysis.get('caller_intent', 'New caller')}",
            notes=""
        )
        
        # Prepare call data
        call_data = {
            "phone_number": phone_number,
            "caller_name": caller_name,
            "urgency": analysis.get("urgency", "LOW"),
            "status": self.status_manager.get_status().value,
            "message": analysis.get("main_message", "New caller introduction"),
            "relationship": "unknown",
            "is_known_caller": False,
            "conversation_summary": analysis.get("caller_intent", "First time call"),
            "additional_notes": [],
            "start_time": self.call_start_time,
            "end_time": None
        }
        
        return call_data
    
    def _listen_to_caller(self, caller_name: str) -> Optional[str]:
        """Listen to caller's speech and display properly"""
        if self.simulation_mode:
            response = self.speech_handler.listen_simulate()
        else:
            response = self.speech_handler.listen_with_retry(max_retries=2)
        
        # Print caller's response ONLY ONCE
        if response:
            print(f"\n👤 {caller_name}: {response}")
        
        return response
    
    def _collect_message(self, caller_name: str) -> str:
        """Collect the main message from caller"""
        collect_msg = f"Please tell me your message for {settings.OWNER_NAME}, and I'll make sure it reaches him."
        self.speech_handler.speak(collect_msg)
        
        message = self._listen_to_caller(caller_name)
        
        if not message:
            message = "Caller did not leave a message"
        
        # Confirm understanding
        confirm_msg = f"Got it. I'll inform {settings.OWNER_NAME}."
        self.speech_handler.speak(confirm_msg)
        
        return message
    
    def _ask_anything_else(self) -> bool:
        """Ask if caller has anything else to add"""
        question = f"Is there anything else you'd like me to tell {settings.OWNER_NAME}?"
        self.speech_handler.speak(question)
        
        if self.simulation_mode:
            response = self.speech_handler.listen_simulate()
            if response:
                return not self.ai_engine.should_end_call(response)
            return False
        else:
            return self.speech_handler.get_yes_no_response()
    
    def _end_call(self, call_data: Dict):
        """End the call gracefully"""
        # Get analysis from AI
        analysis = self.ai_engine.analyze_conversation_intent() if self.ai_engine.conversation_history else {}
        
        closing_msg = self.ai_engine.generate_summary_message(analysis)
        self.speech_handler.speak(closing_msg)
        
        goodbye = "Goodbye!"
        self.speech_handler.speak(goodbye)
        
        print_call_ended()
        
        # Update end time
        call_data["end_time"] = self.call_end_time
    
    def _generate_summary(self, call_data: Dict):
        """Generate and display call summary"""
        summary = self.summarizer.generate_summary(call_data)
        
        # Display summary
        print("\n")
        print(self.summarizer.format_for_display(summary))
        print("\n")
        
        # Save summary to file (optional)
        from pathlib import Path
        summary_dir = Path(settings.ROOT_DIR) / "data" / "call_summaries"
        summary_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_file = summary_dir / f"call_{timestamp}_{call_data['caller_name'].replace(' ', '_')}.json"
        
        self.summarizer.save_to_file(summary, str(summary_file))
    
    def _create_failed_call_data(self, phone_number: str, caller_name: str) -> Dict:
        """Create call data for failed calls"""
        return {
            "phone_number": phone_number,
            "caller_name": caller_name,
            "urgency": "LOW",
            "status": self.status_manager.get_status().value,
            "message": "Call failed - unable to capture caller's message",
            "relationship": "unknown",
            "is_known_caller": False,
            "conversation_summary": "Call was disconnected or audio capture failed",
            "additional_notes": [],
            "start_time": self.call_start_time,
            "end_time": datetime.now()
        }
    
    def cleanup(self):
        """Clean up resources"""
        self.speech_handler.cleanup()
        self.ai_engine.reset_conversation()


# ==================== TEST FUNCTIONS ====================
if __name__ == "__main__":
    print("🧪 Testing Call Flow Orchestrator...\n")
    print("="*60)
    print("This will simulate a complete call flow")
    print("="*60)
    
    from core.status import StatusManager, Status
    
    # Test with known caller in simulation mode
    print("\n" + "="*60)
    print("TEST: Known Caller (Krishna) - Simulation Mode")
    print("="*60)
    
    status_mgr = StatusManager(Status.BUSY)
    call_flow = CallFlow(status_mgr, simulation_mode=True)
    
    print("\n🎬 Starting simulated call...")
    print("   (You'll type responses instead of speaking)\n")
    
    try:
        call_flow.handle_incoming_call("+919876543210")
    except KeyboardInterrupt:
        print("\n\n⚠️ Call interrupted by user")
    finally:
        call_flow.cleanup()
    
    print("\n\n" + "="*60)
    print("✅ Call flow test completed!")
    print("="*60)
    
    print("\n💡 TIP: Check data/call_summaries/ for the saved summary file")