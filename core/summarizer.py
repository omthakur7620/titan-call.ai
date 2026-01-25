"""
Call Summarizer
Generates structured call summaries for Om's review
Python Version: 3.11+
"""

from typing import Dict, Optional
from datetime import datetime
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings


class CallSummarizer:
    """Generates comprehensive call summaries"""
    
    def __init__(self):
        self.summary_template = {
            "caller_name": "",
            "phone_number": "",
            "urgency": "LOW",
            "status": "",
            "message": "",
            "action": "",
            "duration": "",
            "timestamp": "",
            "relationship": "",
            "is_known_caller": False,
            "conversation_summary": "",
            "additional_notes": []
        }
    
    def generate_summary(self, call_data: Dict) -> Dict:
        """
        Generate comprehensive call summary
        
        Args:
            call_data: Dictionary containing all call information
            
        Returns:
            Formatted summary dictionary
        """
        summary = self.summary_template.copy()
        
        # Basic information
        summary["caller_name"] = call_data.get("caller_name", "Unknown")
        summary["phone_number"] = call_data.get("phone_number", "N/A")
        summary["urgency"] = call_data.get("urgency", "LOW")
        summary["status"] = call_data.get("status", "UNKNOWN")
        summary["message"] = call_data.get("message", "No message provided")
        summary["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        summary["relationship"] = call_data.get("relationship", "unknown")
        summary["is_known_caller"] = call_data.get("is_known_caller", False)
        summary["conversation_summary"] = call_data.get("conversation_summary", "")
        summary["additional_notes"] = call_data.get("additional_notes", [])
        
        # Calculate duration
        if "start_time" in call_data and "end_time" in call_data:
            duration_seconds = (call_data["end_time"] - call_data["start_time"]).total_seconds()
            summary["duration"] = self._format_duration(duration_seconds)
        else:
            summary["duration"] = "N/A"
        
        # Determine action based on urgency and status
        summary["action"] = self._determine_action(
            summary["urgency"],
            summary["status"],
            summary["is_known_caller"]
        )
        
        return summary
    
    def _format_duration(self, seconds: float) -> str:
        """
        Format call duration in human-readable format
        
        Args:
            seconds: Duration in seconds
            
        Returns:
            Formatted duration string
        """
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        
        if minutes > 0:
            return f"{minutes}m {secs}s"
        else:
            return f"{secs}s"
    
    def _determine_action(self, urgency: str, status: str, is_known: bool) -> str:
        """
        Determine recommended action based on call details
        
        Args:
            urgency: HIGH or LOW
            status: Om's status during call
            is_known: Whether caller is known
            
        Returns:
            Action recommendation
        """
        if urgency == "HIGH":
            if status == "AVAILABLE":
                return "⚡ Connect to caller immediately"
            elif status == "DRIVING":
                return "⚡ Notify Om to pull over and call back ASAP"
            elif status == "IN_MEETING":
                return "⚡ Send urgent notification to Om during meeting"
            else:  # BUSY
                return "⚡ Interrupt Om for urgent matter"
        else:  # LOW urgency
            if status == "AVAILABLE":
                return "📞 Om can call back at convenience"
            elif is_known:
                return "📝 Add to Om's callback list (known contact)"
            else:
                return "📝 Review message and decide on callback"
    
    def format_for_display(self, summary: Dict) -> str:
        """
        Format summary for CLI display
        
        Args:
            summary: Summary dictionary
            
        Returns:
            Formatted string for display
        """
        lines = []
        lines.append("=" * 60)
        lines.append("--- CALL SUMMARY ---")
        lines.append("=" * 60)
        lines.append(f"📅 Timestamp: {summary['timestamp']}")
        lines.append(f"👤 Caller Name: {summary['caller_name']}")
        
        if summary['is_known_caller']:
            lines.append(f"🤝 Relationship: {summary['relationship'].replace('_', ' ').title()}")
        
        lines.append(f"📱 Number: {summary['phone_number']}")
        lines.append(f"⚡ Urgency: {summary['urgency']}")
        lines.append(f"📊 Status During Call: {summary['status']}")
        lines.append(f"⏱️  Call Duration: {summary['duration']}")
        lines.append("")
        lines.append(f"💬 Message:")
        lines.append(f"   \"{summary['message']}\"")
        
        if summary['conversation_summary']:
            lines.append("")
            lines.append(f"📝 Conversation Summary:")
            lines.append(f"   {summary['conversation_summary']}")
        
        if summary['additional_notes']:
            lines.append("")
            lines.append(f"📌 Additional Notes:")
            for note in summary['additional_notes']:
                lines.append(f"   • {note}")
        
        lines.append("")
        lines.append(f"✅ Recommended Action:")
        lines.append(f"   {summary['action']}")
        lines.append("=" * 60)
        
        return "\n".join(lines)
    
    def format_for_sms(self, summary: Dict) -> str:
        """
        Format summary as SMS notification for Om
        
        Args:
            summary: Summary dictionary
            
        Returns:
            SMS-formatted string (under 160 chars if possible)
        """
        urgency_emoji = "🚨" if summary['urgency'] == "HIGH" else "📞"
        
        sms = f"{urgency_emoji} Call from {summary['caller_name']} "
        
        if summary['is_known_caller']:
            sms += f"({summary['relationship'].replace('_', ' ')}) "
        
        sms += f"- {summary['message'][:80]}"
        
        if summary['urgency'] == "HIGH":
            sms += " [URGENT]"
        
        return sms
    
    def format_for_email(self, summary: Dict) -> str:
        """
        Format summary as email for Om
        
        Args:
            summary: Summary dictionary
            
        Returns:
            Email-formatted string
        """
        subject = f"{'[URGENT] ' if summary['urgency'] == 'HIGH' else ''}Call from {summary['caller_name']}"
        
        body = f"""
Dear {settings.OWNER_NAME},

You received a call from {summary['caller_name']} ({summary['phone_number']}).

Urgency Level: {summary['urgency']}
Your Status: {summary['status']}
Call Duration: {summary['duration']}
Time: {summary['timestamp']}

Message:
{summary['message']}

"""
        
        if summary['conversation_summary']:
            body += f"""
Conversation Summary:
{summary['conversation_summary']}

"""
        
        if summary['is_known_caller']:
            body += f"""
Caller Details:
- Relationship: {summary['relationship'].replace('_', ' ').title()}
- This is a known contact
"""
        
        body += f"""
Recommended Action:
{summary['action']}

---
This summary was generated by Titan AI
"""
        
        return {"subject": subject, "body": body}
    
    def save_to_file(self, summary: Dict, filepath: str):
        """
        Save summary to file
        
        Args:
            summary: Summary dictionary
            filepath: Path to save file
        """
        import json
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            print(f"✅ Summary saved to: {filepath}")
        except Exception as e:
            print(f"❌ Failed to save summary: {e}")


# ==================== TEST FUNCTIONS ====================
if __name__ == "__main__":
    print("🧪 Testing Call Summarizer...\n")
    
    # Test 1: Create summarizer
    print("Test 1: Initialize Summarizer")
    print("="*60)
    summarizer = CallSummarizer()
    print("✅ Summarizer initialized\n")
    
    # Test 2: Generate summary for high urgency known caller
    print("Test 2: High Urgency Known Caller Summary")
    print("="*60)
    
    high_urgency_call = {
        "caller_name": "Krishna",
        "phone_number": "+919876543210",
        "urgency": "HIGH",
        "status": "BUSY",
        "message": "Need to discuss urgent project issue. Client is waiting for response.",
        "relationship": "close_friend",
        "is_known_caller": True,
        "conversation_summary": "Krishna called about urgent project deadline. Client needs immediate response on technical specifications.",
        "additional_notes": [
            "Mentioned client is in different timezone",
            "Has been trying to reach for 2 hours"
        ],
        "start_time": datetime.now(),
        "end_time": datetime.now()
    }
    
    # Simulate 2 minute call
    from datetime import timedelta
    high_urgency_call["end_time"] = high_urgency_call["start_time"] + timedelta(minutes=2, seconds=15)
    
    summary = summarizer.generate_summary(high_urgency_call)
    print(summarizer.format_for_display(summary))
    
    # Test 3: Low urgency unknown caller
    print("\n\nTest 3: Low Urgency Unknown Caller Summary")
    print("="*60)
    
    low_urgency_call = {
        "caller_name": "Amit Sharma",
        "phone_number": "+919999999999",
        "urgency": "LOW",
        "status": "IN_MEETING",
        "message": "Wanted to introduce himself and discuss potential collaboration",
        "relationship": "unknown",
        "is_known_caller": False,
        "conversation_summary": "First time caller. Works at StartupX, interested in discussing partnership opportunities.",
        "additional_notes": ["Will send email with details"],
        "start_time": datetime.now(),
        "end_time": datetime.now() + timedelta(minutes=1, seconds=45)
    }
    
    summary2 = summarizer.generate_summary(low_urgency_call)
    print(summarizer.format_for_display(summary2))
    
    # Test 4: SMS format
    print("\n\nTest 4: SMS Notification Format")
    print("="*60)
    sms = summarizer.format_for_sms(summary)
    print(f"SMS ({len(sms)} chars):")
    print(sms)
    
    # Test 5: Email format
    print("\n\nTest 5: Email Format")
    print("="*60)
    email = summarizer.format_for_email(summary)
    print(f"Subject: {email['subject']}")
    print(f"\n{email['body']}")
    
    # Test 6: Save to file
    print("\n\nTest 6: Save Summary to File")
    print("="*60)
    import tempfile
    import os
    
    temp_file = os.path.join(tempfile.gettempdir(), "test_summary.json")
    summarizer.save_to_file(summary, temp_file)
    
    print(f"\nSummary saved to: {temp_file}")
    print("You can view it with: cat", temp_file)
    
    print("\n✅ All summarizer tests completed!")