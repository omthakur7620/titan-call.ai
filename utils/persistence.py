"""
Caller Database Persistence
Handles reading/writing caller information to JSON storage
Python Version: 3.11+
"""

import json
from typing import Optional, Dict, Any
from datetime import datetime
from pathlib import Path
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import settings


class CallerDatabase:
    """Manages caller information storage and retrieval"""
    
    def __init__(self, db_path: Path = settings.CALLERS_DB_PATH):
        self.db_path = db_path
        self._ensure_db_exists()
    
    def _ensure_db_exists(self):
        """Create database file if it doesn't exist"""
        if not self.db_path.exists():
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._save_data({})
            print(f"✅ Created new caller database: {self.db_path}")
    
    def _load_data(self) -> Dict[str, Any]:
        """Load all caller data from JSON file"""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            print("⚠️ Corrupted database, resetting...")
            return {}
        except Exception as e:
            print(f"❌ Error loading database: {e}")
            return {}
    
    def _save_data(self, data: Dict[str, Any]):
        """Save all caller data to JSON file"""
        try:
            with open(self.db_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error saving database: {e}")
    
    def get_caller(self, phone_number: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve caller information by phone number
        
        Args:
            phone_number: Caller's phone number
            
        Returns:
            Caller info dict if found, None if unknown
        """
        data = self._load_data()
        caller_info = data.get(phone_number)
        
        if caller_info:
            print(f"✅ Known caller found: {caller_info['name']}")
        else:
            print(f"⚠️ Unknown caller: {phone_number}")
        
        return caller_info
    
    def is_known_caller(self, phone_number: str) -> bool:
        """Check if caller exists in database"""
        return phone_number in self._load_data()
    
    def add_caller(self, phone_number: str, name: str, 
                   location: str = "", company: str = "",
                   relationship: str = "unknown",
                   background: str = "",
                   notes: str = "") -> Dict[str, Any]:
        """
        Add new caller to database
        
        Args:
            phone_number: Caller's phone number
            name: Caller's name
            location: Where they're calling from
            company: Their company/organization
            relationship: Type of relationship with Om
            background: Background information
            notes: Additional notes
            
        Returns:
            The newly created caller record
        """
        data = self._load_data()
        
        caller_info = {
            "name": name,
            "relationship": relationship,
            "background": background or f"Contact from {location or 'unknown location'}",
            "company": company,
            "location": location,
            "first_call_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "last_call_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "last_conversation_summary": "First call - introduced themselves",
            "total_calls": 1,
            "urgency_history": [],
            "notes": notes,
            "tags": []
        }
        
        data[phone_number] = caller_info
        self._save_data(data)
        
        print(f"✅ Added new caller: {name} ({phone_number})")
        return caller_info
    
    def update_last_call(self, phone_number: str, 
                        conversation_summary: str,
                        urgency: str):
        """
        Update caller's last call information
        
        Args:
            phone_number: Caller's phone number
            conversation_summary: Brief summary of this call
            urgency: HIGH or LOW
        """
        data = self._load_data()
        
        if phone_number in data:
            data[phone_number]["last_call_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            data[phone_number]["last_conversation_summary"] = conversation_summary
            data[phone_number]["total_calls"] = data[phone_number].get("total_calls", 0) + 1
            
            # Track urgency history (keep last 10)
            urgency_history = data[phone_number].get("urgency_history", [])
            urgency_history.append(urgency)
            data[phone_number]["urgency_history"] = urgency_history[-10:]
            
            self._save_data(data)
            print(f"✅ Updated call history for: {data[phone_number]['name']}")
    
    def get_caller_context(self, caller_info: Dict[str, Any]) -> str:
        """
        Generate formatted context string for AI prompt
        
        Args:
            caller_info: Caller information dictionary
            
        Returns:
            Formatted context string for AI
        """
        context = f"""
Name: {caller_info['name']}
Relationship: {caller_info['relationship']}
Background: {caller_info['background']}
Company: {caller_info.get('company', 'N/A')}
Total Calls: {caller_info.get('total_calls', 1)}
Last Call: {caller_info.get('last_call_date', 'First call')}
Last Conversation: {caller_info.get('last_conversation_summary', 'No previous conversation')}
Notes: {caller_info.get('notes', 'None')}
        """.strip()
        
        return context
    
    def list_all_callers(self) -> Dict[str, Any]:
        """Return all callers in database"""
        return self._load_data()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        data = self._load_data()
        return {
            "total_callers": len(data),
            "total_calls": sum(c.get("total_calls", 1) for c in data.values()),
            "relationships": self._count_relationships(data)
        }
    
    def _count_relationships(self, data: Dict[str, Any]) -> Dict[str, int]:
        """Count callers by relationship type"""
        counts = {}
        for caller in data.values():
            rel = caller.get("relationship", "unknown")
            counts[rel] = counts.get(rel, 0) + 1
        return counts


# ==================== TEST FUNCTIONS ====================
def create_sample_database():
    """Create sample callers for testing"""
    db = CallerDatabase()
    
    # Sample caller 1: Close friend
    db.add_caller(
        phone_number="+919876543210",
        name="Krishna",
        location="Mumbai",
        company="TechCorp India",
        relationship="close_friend",
        background="Childhood friend from college, works in tech startup, loves cricket and coding",
        notes="Always asks about Om's health first. Prefers evening calls. Very punctual."
    )
    
    # Sample caller 2: Business partner
    db.add_caller(
        phone_number="+918888888888",
        name="Rajesh Kumar",
        location="Delhi",
        company="Digital Boost Agency",
        relationship="business_partner",
        background="Co-founder of previous venture, now runs marketing agency. Very experienced in digital marketing.",
        notes="Very busy person, usually calls for urgent matters. Direct communicator."
    )
    
    # Update with mock conversation history
    db.update_last_call(
        phone_number="+919876543210",
        conversation_summary="Discussed his new project launch, was excited about Series A funding",
        urgency="LOW"
    )
    
    print("✅ Sample database created with 2 callers")


if __name__ == "__main__":
    print("🧪 Testing Caller Database...\n")
    
    # Test 1: Create sample database
    print("Test 1: Creating sample database")
    create_sample_database()
    
    # Test 2: Retrieve known caller
    print("\nTest 2: Retrieving known caller")
    db = CallerDatabase()
    caller = db.get_caller("+919876543210")
    if caller:
        print(f"  Name: {caller['name']}")
        print(f"  Relationship: {caller['relationship']}")
        print(f"  Background: {caller['background'][:50]}...")
    
    # Test 3: Check unknown caller
    print("\nTest 3: Checking unknown caller")
    unknown = db.get_caller("+919999999999")
    print(f"  Is known: {unknown is not None}")
    
    # Test 4: Get context for AI
    print("\nTest 4: Generating AI context")
    if caller:
        context = db.get_caller_context(caller)
        print(context)
    
    # Test 5: Database stats
    print("\nTest 5: Database statistics")
    stats = db.get_stats()
    print(f"  Total callers: {stats['total_callers']}")
    print(f"  Total calls: {stats['total_calls']}")
    print(f"  Relationships: {stats['relationships']}")
    
    print("\n✅ All tests completed!")