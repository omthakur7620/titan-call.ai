"""
Status Manager
Manages Om's availability status and provides context-aware responses
Python Version: 3.11+
"""

from enum import Enum
from typing import Dict, Optional
from datetime import datetime
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings


class Status(Enum):
    """Om's availability status types"""
    AVAILABLE = "AVAILABLE"
    BUSY = "BUSY"
    DRIVING = "DRIVING"
    IN_MEETING = "IN_MEETING"


class StatusManager:
    """Manages Om's current status and generates appropriate responses"""
    
    def __init__(self, initial_status: Status = Status.AVAILABLE):
        self.current_status = initial_status
        self.status_set_time = datetime.now()
        self.status_history = []
        self._log_status_change(initial_status)
    
    def set_status(self, status: Status):
        """
        Set Om's current status
        
        Args:
            status: New status from Status enum
        """
        old_status = self.current_status
        self.current_status = status
        self.status_set_time = datetime.now()
        self._log_status_change(status)
        
        print(f"📊 Status updated: {old_status.value} → {status.value}")
    
    def get_status(self) -> Status:
        """Get current status"""
        return self.current_status
    
    def get_status_response(self, caller_relationship: str = "unknown") -> str:
        """
        Get status-appropriate response for caller
        
        Args:
            caller_relationship: Type of relationship (close_friend, business_partner, etc.)
            
        Returns:
            Appropriate status message based on relationship
        """
        base_message = settings.STATUS_RESPONSES.get(
            self.current_status.value,
            f"{settings.OWNER_NAME} is currently unavailable."
        )
        
        # Adjust tone based on relationship
        if caller_relationship in ["close_friend", "family"]:
            return self._make_friendly(base_message)
        elif caller_relationship in ["business_partner", "colleague"]:
            return self._make_professional_friendly(base_message)
        else:
            return base_message
    
    def _make_friendly(self, message: str) -> str:
        """Make message more friendly for close contacts"""
        friendly_variations = {
            Status.BUSY: f"{settings.OWNER_NAME} is tied up with something right now.",
            Status.DRIVING: f"{settings.OWNER_NAME} is on the road at the moment.",
            Status.IN_MEETING: f"{settings.OWNER_NAME} is in a meeting, but I can help you.",
            Status.AVAILABLE: f"{settings.OWNER_NAME} is around!"
        }
        return friendly_variations.get(self.current_status, message)
    
    def _make_professional_friendly(self, message: str) -> str:
        """Make message professional but warm for business contacts"""
        return message  # Use default professional tone
    
    def should_ask_urgency(self) -> bool:
        """
        Determine if AI should ask about urgency based on status
        
        Returns:
            True if status indicates Om might not be immediately available
        """
        return self.current_status != Status.AVAILABLE
    
    def get_urgency_question(self, caller_name: Optional[str] = None) -> str:
        """
        Get appropriate urgency question based on status and caller
        
        Args:
            caller_name: Name of caller (if known)
            
        Returns:
            Natural urgency question
        """
        if self.current_status == Status.AVAILABLE:
            if caller_name:
                return f"How can I help you today, {caller_name}?"
            return "How can I help you today?"
        
        # For non-available statuses
        urgency_questions = {
            Status.BUSY: "Is this something urgent? I can interrupt if needed.",
            Status.DRIVING: "Is this urgent? I can have him pull over if it's critical.",
            Status.IN_MEETING: "Is this urgent? I can pass a note if it's important."
        }
        
        return urgency_questions.get(
            self.current_status,
            "Is anything urgent that needs immediate attention?"
        )
    
    def get_followup_response(self, urgency: str) -> str:
        """
        Get appropriate followup based on urgency and status
        
        Args:
            urgency: HIGH or LOW
            
        Returns:
            Appropriate response message
        """
        if urgency == "HIGH":
            if self.current_status == Status.AVAILABLE:
                return f"Let me connect you with {settings.OWNER_NAME} right away."
            elif self.current_status == Status.DRIVING:
                return f"I'll notify {settings.OWNER_NAME} immediately to call you back."
            elif self.current_status == Status.IN_MEETING:
                return f"I'll send an urgent message to {settings.OWNER_NAME} right now."
            else:  # BUSY
                return f"I'll interrupt {settings.OWNER_NAME} for you."
        else:  # LOW urgency
            return f"I'll make sure {settings.OWNER_NAME} gets your message."
    
    def _log_status_change(self, status: Status):
        """Log status change for history tracking"""
        self.status_history.append({
            "status": status.value,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
        # Keep only last 50 status changes
        if len(self.status_history) > 50:
            self.status_history = self.status_history[-50:]
    
    def get_status_duration(self) -> str:
        """Get how long current status has been active"""
        duration = datetime.now() - self.status_set_time
        
        hours = duration.seconds // 3600
        minutes = (duration.seconds % 3600) // 60
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def get_status_info(self) -> Dict:
        """Get complete status information"""
        return {
            "current_status": self.current_status.value,
            "duration": self.get_status_duration(),
            "set_at": self.status_set_time.strftime("%Y-%m-%d %H:%M:%S"),
            "should_ask_urgency": self.should_ask_urgency()
        }


# ==================== TEST FUNCTIONS ====================
if __name__ == "__main__":
    print("🧪 Testing Status Manager...\n")
    
    # Test 1: Initialize with default status
    print("Test 1: Initialize StatusManager")
    sm = StatusManager(Status.AVAILABLE)
    print(f"  Current status: {sm.get_status().value}")
    print(f"  Should ask urgency: {sm.should_ask_urgency()}")
    
    # Test 2: Change status
    print("\nTest 2: Change status to BUSY")
    sm.set_status(Status.BUSY)
    print(f"  Current status: {sm.get_status().value}")
    print(f"  Should ask urgency: {sm.should_ask_urgency()}")
    
    # Test 3: Get status responses for different relationships
    print("\nTest 3: Status responses by relationship")
    print("  Close friend:")
    print(f"    {sm.get_status_response('close_friend')}")
    print("  Business partner:")
    print(f"    {sm.get_status_response('business_partner')}")
    print("  Unknown:")
    print(f"    {sm.get_status_response('unknown')}")
    
    # Test 4: Urgency questions
    print("\nTest 4: Urgency questions")
    sm.set_status(Status.DRIVING)
    print(f"  Status: {sm.get_status().value}")
    print(f"  Question: {sm.get_urgency_question('Krishna')}")
    
    sm.set_status(Status.IN_MEETING)
    print(f"  Status: {sm.get_status().value}")
    print(f"  Question: {sm.get_urgency_question()}")
    
    # Test 5: Followup responses
    print("\nTest 5: Followup responses")
    print("  HIGH urgency:")
    print(f"    {sm.get_followup_response('HIGH')}")
    print("  LOW urgency:")
    print(f"    {sm.get_followup_response('LOW')}")
    
    # Test 6: Status info
    print("\nTest 6: Complete status info")
    import time
    time.sleep(2)  # Wait 2 seconds
    info = sm.get_status_info()
    print(f"  Status: {info['current_status']}")
    print(f"  Duration: {info['duration']}")
    print(f"  Set at: {info['set_at']}")
    print(f"  Ask urgency: {info['should_ask_urgency']}")
    
    # Test 7: All status types
    print("\nTest 7: Testing all status types")
    for status in Status:
        sm.set_status(status)
        print(f"  {status.value}:")
        print(f"    Response: {sm.get_status_response('close_friend')}")
        print(f"    Urgency Q: {sm.get_urgency_question('Krishna')}")
    
    print("\n✅ All tests completed!")