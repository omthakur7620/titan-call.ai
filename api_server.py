"""
Titan AI - FastAPI Backend Server
Exposes AI assistant functionality via REST API and WebSocket
For React + Electron frontend
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime
import asyncio
import json
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.status import StatusManager, Status
from core.ai_engine import TitanAI
from core.summarizer import CallSummarizer
from utils.persistence import CallerDatabase
import config.settings as settings

# Initialize FastAPI
app = FastAPI(
    title="Titan AI API",
    description="Om's Personal AI Assistant Backend",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
status_manager = StatusManager(Status.AVAILABLE)
caller_db = CallerDatabase()
ai_engine = TitanAI(status_manager, caller_db)
summarizer = CallSummarizer()

# Active WebSocket connections
active_connections: List[WebSocket] = []


# ==================== Pydantic Models ====================

class StatusUpdate(BaseModel):
    status: str  # AVAILABLE, BUSY, DRIVING, IN_MEETING


class IncomingCall(BaseModel):
    phone_number: str


class CallerMessage(BaseModel):
    message: str
    phone_number: str


class CallEndRequest(BaseModel):
    phone_number: str


# ==================== Helper Functions ====================

async def broadcast_message(message: dict):
    """Broadcast message to all connected WebSocket clients"""
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_json(message)
        except:
            disconnected.append(connection)
    
    # Remove disconnected clients
    for conn in disconnected:
        active_connections.remove(conn)


# ==================== REST API Endpoints ====================

@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "online",
        "message": "Titan AI Backend API",
        "version": "1.0.0"
    }


@app.get("/api/status")
async def get_status():
    """Get Om's current status"""
    status_info = status_manager.get_status_info()
    return {
        "status": status_info["current_status"],
        "duration": status_info["duration"],
        "set_at": status_info["set_at"]
    }


@app.post("/api/status")
async def update_status(status_update: StatusUpdate):
    """Update Om's status"""
    try:
        status_enum = Status[status_update.status]
        status_manager.set_status(status_enum)
        
        # Broadcast to all connected clients
        await broadcast_message({
            "type": "status_update",
            "data": {
                "status": status_update.status,
                "timestamp": datetime.now().isoformat()
            }
        })
        
        return {"success": True, "status": status_update.status}
    except KeyError:
        raise HTTPException(status_code=400, detail="Invalid status")


@app.get("/api/callers")
async def get_callers():
    """Get all known callers"""
    callers = caller_db.list_all_callers()
    
    # Format for frontend
    caller_list = []
    for phone, info in callers.items():
        caller_list.append({
            "phone_number": phone,
            "name": info.get("name"),
            "relationship": info.get("relationship"),
            "company": info.get("company"),
            "total_calls": info.get("total_calls", 0),
            "last_call": info.get("last_call_date")
        })
    
    return {"callers": caller_list}


@app.get("/api/callers/{phone_number}")
async def get_caller_info(phone_number: str):
    """Get specific caller information"""
    caller_info = caller_db.get_caller(phone_number)
    
    if not caller_info:
        return {
            "is_known": False,
            "phone_number": phone_number
        }
    
    return {
        "is_known": True,
        "phone_number": phone_number,
        **caller_info
    }


@app.get("/api/history")
async def get_call_history():
    """Get call history"""
    summary_dir = Path(settings.ROOT_DIR) / "data" / "call_summaries"
    
    if not summary_dir.exists():
        return {"calls": []}
    
    summaries = sorted(summary_dir.glob("*.json"), reverse=True)
    
    history = []
    for summary_file in summaries[:20]:  # Last 20 calls
        try:
            with open(summary_file, 'r') as f:
                data = json.load(f)
                history.append(data)
        except:
            continue
    
    return {"calls": history}


@app.get("/api/stats")
async def get_stats():
    """Get system statistics"""
    db_stats = caller_db.get_stats()
    
    # Count call history
    summary_dir = Path(settings.ROOT_DIR) / "data" / "call_summaries"
    total_calls = len(list(summary_dir.glob("*.json"))) if summary_dir.exists() else 0
    
    return {
        "total_callers": db_stats["total_callers"],
        "total_calls": total_calls,
        "relationships": db_stats["relationships"],
        "current_status": status_manager.get_status().value
    }


@app.post("/api/call/start")
async def start_call(incoming_call: IncomingCall):
    """Start a new call simulation"""
    phone_number = incoming_call.phone_number
    
    # Check if caller is known
    caller_info = caller_db.get_caller(phone_number)
    is_known = caller_info is not None
    
    # Reset AI conversation
    ai_engine.reset_conversation()
    ai_engine.set_caller_info(caller_info)
    
    # Generate greeting
    greeting = ai_engine.generate_greeting(caller_info, status_manager.get_status())
    
    # Broadcast call start
    await broadcast_message({
        "type": "call_started",
        "data": {
            "phone_number": phone_number,
            "is_known": is_known,
            "caller_name": caller_info.get("name") if caller_info else "Unknown",
            "greeting": greeting,
            "status": status_manager.get_status().value,
            "timestamp": datetime.now().isoformat()
        }
    })
    
    return {
        "success": True,
        "phone_number": phone_number,
        "is_known": is_known,
        "caller_info": caller_info,
        "greeting": greeting
    }


@app.post("/api/call/message")
async def process_message(caller_message: CallerMessage):
    """Process caller's message and get AI response"""
    
    # Get AI response
    ai_response = ai_engine.get_ai_response(caller_message.message)
    
    # Broadcast message exchange
    await broadcast_message({
        "type": "message_exchange",
        "data": {
            "caller_message": caller_message.message,
            "ai_response": ai_response,
            "timestamp": datetime.now().isoformat()
        }
    })
    
    return {
        "success": True,
        "ai_response": ai_response
    }


@app.post("/api/call/end")
async def end_call(call_end: CallEndRequest):
    """End call and generate summary"""
    
    # Analyze conversation
    analysis = ai_engine.analyze_conversation_intent()
    
    # Get caller info
    caller_info = caller_db.get_caller(call_end.phone_number)
    caller_name = caller_info.get("name") if caller_info else "Unknown Caller"
    
    # Prepare call data
    call_data = {
        "phone_number": call_end.phone_number,
        "caller_name": caller_name,
        "urgency": analysis.get("urgency", "LOW"),
        "status": status_manager.get_status().value,
        "message": analysis.get("main_message", "Conversation logged"),
        "relationship": caller_info.get("relationship", "unknown") if caller_info else "unknown",
        "is_known_caller": caller_info is not None,
        "conversation_summary": analysis.get("caller_intent", "Call completed"),
        "additional_notes": [],
        "start_time": datetime.now(),
        "end_time": datetime.now()
    }
    
    # Generate summary
    summary = summarizer.generate_summary(call_data)
    
    # Save summary
    summary_dir = Path(settings.ROOT_DIR) / "data" / "call_summaries"
    summary_dir.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_file = summary_dir / f"call_{timestamp}_{caller_name.replace(' ', '_')}.json"
    summarizer.save_to_file(summary, str(summary_file))
    
    # Update database if known caller
    if caller_info:
        caller_db.update_last_call(
            call_end.phone_number,
            call_data["conversation_summary"],
            call_data["urgency"]
        )
    
    # Broadcast call end
    await broadcast_message({
        "type": "call_ended",
        "data": {
            "summary": summary,
            "timestamp": datetime.now().isoformat()
        }
    })
    
    return {
        "success": True,
        "summary": summary
    }


# ==================== WebSocket Endpoint ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time updates"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        # Send initial connection message
        await websocket.send_json({
            "type": "connected",
            "data": {
                "message": "Connected to Titan AI",
                "timestamp": datetime.now().isoformat()
            }
        })
        
        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_text()
            # Echo back for now (can add more logic later)
            await websocket.send_json({
                "type": "echo",
                "data": {"message": data}
            })
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        print("WebSocket disconnected")


# ==================== Run Server ====================

if __name__ == "__main__":
    import uvicorn
    
    print("="*60)
    print("🚀 Starting Titan AI Backend Server")
    print("="*60)
    print(f"📡 API: http://localhost:8000")
    print(f"📚 Docs: http://localhost:8000/docs")
    print(f"🔌 WebSocket: ws://localhost:8000/ws")
    print("="*60)
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )