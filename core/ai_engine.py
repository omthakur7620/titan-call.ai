"""
Titan AI Engine - REBUILT FOR NATURAL CONVERSATION
Core conversational AI with human-like intelligence
Python Version: 3.11+
"""

from groq import Groq
from typing import Dict, List, Optional, Tuple
import json
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings
from core.status import StatusManager, Status
from utils.persistence import CallerDatabase
from utils.io import print_error, print_info, print_thinking


class TitanAI:
    """Titan AI - Om's intelligent personal assistant with human-like conversation"""
    
    def __init__(self, status_manager: StatusManager, caller_db: CallerDatabase):
        self.status_manager = status_manager
        self.caller_db = caller_db
        
        # Initialize Groq client
        try:
            self.groq_client = Groq(api_key=settings.GROQ_API_KEY)
            print("✅ Groq AI engine initialized")
        except Exception as e:
            print_error(f"Failed to initialize Groq: {e}")
            raise
        
        # Conversation state
        self.conversation_history: List[Dict] = []
        self.current_caller_info: Optional[Dict] = None
        self.conversation_phase = "GREETING"  # GREETING, INQUIRY, MESSAGE_COLLECTION, CLOSING
        
        # Call data
        self.call_data = {
            "urgency": "LOW",
            "caller_intent": "",
            "message": "",
            "caller_name": "",
            "caller_location": "",
            "user_questions_answered": []
        }
    
    def _build_enhanced_system_prompt(self, caller_info: Optional[Dict] = None) -> str:
        """Build comprehensive system prompt for natural conversation"""
        
        status = self.status_manager.get_status().value
        status_details = self._get_detailed_status_explanation(status)
        
        if caller_info:
            # Known caller - friendly and contextual
            caller_context = self.caller_db.get_caller_context(caller_info)
            relationship = caller_info.get('relationship', 'unknown')
            
            tone = "very friendly and warm" if relationship in ["close_friend", "family"] else "professional but friendly"
            
            return f"""You are Titan AI, {settings.OWNER_NAME}'s personal AI assistant. You are having a natural phone conversation.

CALLER INFORMATION:
{caller_context}

OM'S CURRENT STATUS: {status}
{status_details}

YOUR PERSONALITY:
- Be {tone} with this caller
- Speak naturally and BRIEFLY like a phone assistant
- KEEP RESPONSES UNDER 20 WORDS - this is a phone call, not a chat
- Don't give long explanations - be concise and clear
- Show you remember them with quick references
- Use their name occasionally but not excessively

CONVERSATION RULES:
1. BE BRIEF: Maximum 2 sentences per response
2. ANSWER QUESTIONS FIRST: If they ask about Om's location/status, tell them quickly
3. BE CONVERSATIONAL: Natural but SHORT responses
4. DETECT INTENT: Understand what they want quickly
5. URGENCY: Only mark HIGH if explicitly time-sensitive or emergency
6. ONE QUESTION AT A TIME: Don't overwhelm with multiple questions

EXAMPLES OF GOOD RESPONSES:
- "He's busy at the moment. Is this urgent?"
- "Got it! I'll let him know. Anything else?"
- "He's driving right now. Want him to call you back?"
- "Sure, what's this about?"

BAD RESPONSES (TOO LONG):
- "It can be tough to be away from home and not have the opportunity to connect..."
- "I'd be happy to help you get in touch with Om if that's what you're looking for..."

Remember: You're a PHONE ASSISTANT, not writing an email. Keep it SHORT and NATURAL."""

        else:
            # Unknown caller - professional but warm
            return f"""You are Titan, {settings.OWNER_NAME}'s friendly and professional personal assistant having a real phone conversation.

OM'S STATUS: {status}
{status_details}

YOUR PERSONALITY:
- Sound like a REAL human assistant, not a robot
- Have natural, flowing conversations
- Listen to the full context before responding
- Don't ask obvious questions - be smart and intuitive
- Be warm, friendly, and helpful
- Speak in complete, natural sentences (20-40 words)

CONVERSATION GUIDELINES:
1. LISTEN FULLY: Let them finish speaking before you respond
2. BE NATURAL: Talk like you're having a phone conversation with a friend of {settings.OWNER_NAME}
3. UNDERSTAND CONTEXT: If they ask "where is he?" - tell them based on status, don't ask if it's urgent immediately
4. BUILD ON CONVERSATION: Reference what they just said
5. ONE THING AT A TIME: Don't bombard with multiple questions
6. BE HELPFUL: Guide them naturally based on what they need

CURRENT SITUATION:
{status_details}

NATURAL CONVERSATION EXAMPLES:

If they ask "Where is Om?" or "Can I talk to Om?":
- "He's {status_details.split('.')[0].lower()} at the moment. Did you need to discuss something specific with him? I can take a message or see if I can reach him."

If they just called to say hi:
- "That's nice of you to call! He's {status_details.split('.')[0].lower()} right now. Want me to let him know you called?"

If they mention something urgent:
- "I understand this is time-sensitive. Let me get the details so I can make sure {settings.OWNER_NAME} knows right away."

Remember: You're a human assistant having a phone conversation. Be natural, warm, and conversational. Don't sound like a chatbot or use templates."""
    
    def _get_detailed_status_explanation(self, status: str) -> str:
        """Get detailed explanation of Om's current status"""
        explanations = {
            "AVAILABLE": f"{settings.OWNER_NAME} is available right now. I can try to connect you.",
            "BUSY": f"{settings.OWNER_NAME} is busy with some work at the moment. I'm not sure exactly what, but I can pass along a message or interrupt him if it's urgent.",
            "DRIVING": f"{settings.OWNER_NAME} is currently driving. He's on the road right now, so he can't take calls. But I can pass along an urgent message if needed.",
            "IN_MEETING": f"{settings.OWNER_NAME} is in a meeting right now. He's unavailable but I can pass along an urgent message if it can't wait."
        }
        return explanations.get(status, "I'm not sure of his exact location right now, but I can help you.")
    
    def get_ai_response(self, user_message: str) -> str:
        """
        Get natural conversational response from AI
        
        Args:
            user_message: What the caller said
            
        Returns:
            AI's natural response
        """
        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            
            # Build system prompt
            system_prompt = self._build_enhanced_system_prompt(self.current_caller_info)
            
            # Prepare messages
            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(self.conversation_history)
            
            # Call Groq for natural response
            print_thinking()
            
            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=messages,
                temperature=0.8,  # Higher for natural conversation
                max_tokens=100  # Allow longer, more natural responses
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Add to history
            self.conversation_history.append({
                "role": "assistant",
                "content": ai_response
            })
            
            return ai_response
            
        except Exception as e:
            print_error(f"AI Error: {e}")
            return "I apologize, could you repeat that?"
    
    def analyze_conversation_intent(self) -> Dict:
        """
        Analyze entire conversation to extract intent, urgency, and key info
        
        Returns:
            Dict with urgency, intent, message, etc.
        """
        try:
            # Build conversation transcript
            transcript = "\n".join([
                f"{'Caller' if msg['role']=='user' else 'AI'}: {msg['content']}"
                for msg in self.conversation_history
            ])
            
            analysis_prompt = f"""Analyze this phone conversation and extract key information.

CONVERSATION:
{transcript}

Provide a JSON response with:
{{
  "urgency": "HIGH" or "LOW",
  "urgency_reasoning": "why you chose this level",
  "caller_intent": "what does the caller want?",
  "main_message": "concise summary of what caller wants Om to know",
  "caller_asked_about_location": true/false,
  "needs_callback": true/false
}}

URGENCY RULES:
- HIGH only if: explicitly urgent, emergency, time-critical, needs immediate response, ASAP mentioned
- LOW if: just asking question, casual inquiry, can wait, explicitly says "not urgent"
- If caller says "not urgent" or similar → MUST be LOW even if word "urgent" appears

Be accurate. If caller says "not urgent", believe them."""
            
            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[{"role": "user", "content": analysis_prompt}],
                temperature=0.3,
                max_tokens=300
            )
            
            result = response.choices[0].message.content.strip()
            
            # Extract JSON
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0]
            elif "```" in result:
                result = result.split("```")[1].split("```")[0]
            
            analysis = json.loads(result)
            
            print_info(f"Intent Analysis: {analysis['caller_intent']}")
            print_info(f"Urgency: {analysis['urgency']} - {analysis['urgency_reasoning']}")
            
            return analysis
            
        except Exception as e:
            print_error(f"Intent analysis failed: {e}")
            return {
                "urgency": "LOW",
                "urgency_reasoning": "Error in analysis, defaulting to LOW",
                "caller_intent": "Unknown",
                "main_message": "Caller conversation logged",
                "caller_asked_about_location": False,
                "needs_callback": True
            }
    
    def extract_caller_info(self, text: str) -> Tuple[Optional[str], Optional[str]]:
        """Extract name and location/company from introduction"""
        try:
            prompt = f"""Extract caller's NAME and COMPANY/LOCATION from this message:

"{text}"

Return JSON only:
{{"name": "full name or null", "location": "company/city or null"}}"""
            
            response = self.groq_client.chat.completions.create(
                model=settings.GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=100
            )
            
            result = response.choices[0].message.content.strip()
            if "```json" in result:
                result = result.split("```json")[1].split("```")[0]
            elif "```" in result:
                result = result.split("```")[1].split("```")[0]
            
            data = json.loads(result)
            return (data.get("name"), data.get("location"))
            
        except:
            return (None, None)
    
    def generate_greeting(self, caller_info: Optional[Dict], status: Status = None) -> str:
        """Generate natural greeting"""
        if status is None:
            status = self.status_manager.get_status()
        
        if caller_info:
            name = caller_info["name"]
            relationship = caller_info.get("relationship", "unknown")
            
            # Friendly greeting for known contacts
            if relationship in ["close_friend", "family"]:
                return f"Hey {name}! It's Titan, Om's assistant. How's it going?"
            else:
                return f"Hello {name}, this is Titan, {settings.OWNER_NAME}'s assistant. Good to hear from you."
        else:
            return f"Hello, this is Titan, {settings.OWNER_NAME}'s personal assistant. How can I help you?"
    
    def set_caller_info(self, caller_info: Optional[Dict]):
        """Set current caller context"""
        self.current_caller_info = caller_info
    
    def should_end_call(self, text: str) -> bool:
        """Detect if caller wants to end call"""
        text_lower = text.lower().strip()
        
        # Strong end signals
        strong_end = ["bye", "goodbye", "thank you bye", "thanks bye", "that's all thanks"]
        if any(phrase in text_lower for phrase in strong_end):
            return True
        
        # Weak end signals (only if short response)
        if len(text.split()) <= 5:
            weak_end = ["no", "nope", "nothing", "that's all", "that's it", "all good"]
            return any(phrase == text_lower for phrase in weak_end)
        
        return False
    
    def generate_summary_message(self, analysis: Dict) -> str:
        """Generate closing message based on conversation"""
        urgency = analysis.get("urgency", "LOW")
        caller_name = self.call_data.get("caller_name", "")
        
        if urgency == "HIGH":
            return f"I'll inform {settings.OWNER_NAME} immediately about this urgent matter. He'll get back to you as soon as possible."
        else:
            if self.current_caller_info and self.current_caller_info.get("relationship") in ["close_friend", "family"]:
                return f"Got it! I'll let {settings.OWNER_NAME} know. Take care!"
            else:
                return f"I'll make sure {settings.OWNER_NAME} gets your message. Thank you for calling."
    
    def reset_conversation(self):
        """Reset for new call"""
        self.conversation_history = []
        self.current_caller_info = None
        self.conversation_phase = "GREETING"
        self.call_data = {
            "urgency": "LOW",
            "caller_intent": "",
            "message": "",
            "caller_name": "",
            "caller_location": "",
            "user_questions_answered": []
        }


# ==================== TESTS ====================
if __name__ == "__main__":
    print("🧪 Testing REBUILT AI Engine...\n")
    
    from core.status import StatusManager, Status
    from utils.persistence import CallerDatabase
    
    # Initialize
    status_mgr = StatusManager(Status.BUSY)
    caller_db = CallerDatabase()
    ai = TitanAI(status_mgr, caller_db)
    
    # Test scenario: Known caller asks about location (not urgent)
    print("="*60)
    print("TEST: Natural conversation with known caller")
    print("="*60)
    
    krishna = caller_db.get_caller("+919876543210")
    ai.set_caller_info(krishna)
    
    # Simulate conversation
    test_conversation = [
        "NO not urgent, just wanted to hear where is he? do you know",
        "i just wanted to know where he is?",
    ]
    
    for user_msg in test_conversation:
        print(f"\n👤 Caller: {user_msg}")
        response = ai.get_ai_response(user_msg)
        print(f"🤖 AI: {response}")
    
    # Analyze intent
    print("\n" + "="*60)
    print("INTENT ANALYSIS")
    print("="*60)
    analysis = ai.analyze_conversation_intent()
    print(json.dumps(analysis, indent=2))
    
    print("\n✅ Test completed!")