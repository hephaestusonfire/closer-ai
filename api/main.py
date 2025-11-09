import json
import sys
import os

# Add the project root directory to Python path BEFORE other imports
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
from agents.master_agent import create_master_sales_agent
from state.firebase_session_manager import FirebaseSessionManager
from state.state_machine import SalesState
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.runnables import RunnableConfig

app = FastAPI(
    title="Multi-Agent Sales Assistant API",
    description="Production-ready sales agent with SPIN selling framework",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize
session_manager = FirebaseSessionManager()
checkpointer = MemorySaver()
sales_agent = create_master_sales_agent().compile(checkpointer=checkpointer)

# Request/Response Models
class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    user_id: str
    message: str

class ChatResponse(BaseModel):
    session_id: str
    response: str
    current_stage: str
    timestamp: str

class SessionInfo(BaseModel):
    session_id: str
    user_id: str
    current_stage: str
    interaction_count: int
    created_at: Optional[str] = None

class ConversationTurn(BaseModel):
    timestamp: str
    user_message: str
    agent_response: str
    stage: str

class Analytics(BaseModel):
    session_id: str
    total_turns: int
    stages_visited: dict
    conversation_history: List[ConversationTurn]

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint for conversation with sales agent
    
    - **session_id**: Optional. If not provided, new session is created
    - **user_id**: Required. Unique identifier for the user
    - **message**: Required. User's message to the agent
    """
    try:
        # Generate or retrieve session ID
        session_id = request.session_id or str(uuid.uuid4())
        
        # Get existing session state or create new
        existing_state = session_manager.get_session(session_id)
        
        if existing_state:
            current_state = existing_state
        else:
            current_state = {
                "session_id": session_id,
                "user_id": request.user_id,
                "messages": [],
                "current_stage": "GREETING",
                "interaction_count": 0,
                "situation": {},
                "problems": [],
                "implications": [],
                "needs": [],
                "customer_segment": "",
                "budget_range": "",
                "pain_points": [],
                "recommended_products": [],
                "objections_handled": []
            }
        
        # Add user message
        user_message = {
            "role": "user",
            "content": request.message
        }
        current_state["messages"].append(user_message)
        current_state["interaction_count"] = current_state.get("interaction_count", 0) + 1
        
        # Run agent with checkpointing
        config = RunnableConfig(
            configurable={"thread_id": session_id}
        )
        
        # Convert to proper SalesState type
        sales_state = SalesState(
            messages=current_state["messages"],
            current_stage=current_state["current_stage"],
            situation=current_state["situation"],
            problems=current_state["problems"],
            implications=current_state["implications"],
            needs=current_state["needs"],
            customer_segment=current_state["customer_segment"],
            budget_range=current_state["budget_range"],
            pain_points=current_state["pain_points"],
            session_id=current_state["session_id"],
            user_id=current_state["user_id"],
            interaction_count=current_state["interaction_count"],
            recommended_products=current_state["recommended_products"],
            objections_handled=current_state["objections_handled"]
        )
        
        result = sales_agent.invoke(sales_state, config=config)
        
        # Extract assistant response
        assistant_messages = [
            msg for msg in result.get("messages", []) 
            if isinstance(msg, dict) and (msg.get("type") == "ai" or msg.get("role") == "assistant")
        ]
        assistant_response = assistant_messages[-1].get("content", "I'm here to help. Could you tell me more about what you're looking for?") if assistant_messages else "I'm here to help. Could you tell me more about what you're looking for?"
        
        # Update session state - FIXED: properly use the stage from result
        updated_state = {
            "session_id": session_id,
            "user_id": request.user_id,
            "current_stage": result.get("current_stage", current_state.get("current_stage", "GREETING")),
            "messages": result.get("messages", current_state["messages"]),
            "interaction_count": result.get("interaction_count", current_state["interaction_count"]),
            "situation": result.get("situation", current_state["situation"]),
            "problems": result.get("problems", current_state["problems"]),
            "implications": result.get("implications", current_state["implications"]),
            "needs": result.get("needs", current_state["needs"]),
            "customer_segment": result.get("customer_segment", current_state["customer_segment"]),
            "budget_range": result.get("budget_range", current_state["budget_range"]),
            "pain_points": result.get("pain_points", current_state["pain_points"]),
            "recommended_products": result.get("recommended_products", current_state["recommended_products"]),
            "objections_handled": result.get("objections_handled", current_state["objections_handled"])
        }
        
        session_manager.save_session(session_id, updated_state)
        session_manager.save_conversation_turn(
            session_id,
            request.message,
            assistant_response,
            {"stage": updated_state["current_stage"]}
        )
        
        return ChatResponse(
            session_id=session_id,
            response=assistant_response,
            current_stage=updated_state["current_stage"],
            timestamp=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")

@app.get("/session/{session_id}", response_model=SessionInfo)
async def get_session(session_id: str):
    """Retrieve session information by session ID"""
    state = session_manager.get_session(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return SessionInfo(
        session_id=session_id,
        user_id=state.get("user_id", ""),
        current_stage=state.get("current_stage", "GREETING"),
        interaction_count=state.get("interaction_count", 0),
        created_at=datetime.utcnow().isoformat()
    )

@app.get("/user/{user_id}/sessions")
async def get_user_sessions(user_id: str):
    """Get all sessions for a specific user"""
    sessions = session_manager.get_user_sessions(user_id, limit=10)
    return {"user_id": user_id, "sessions": sessions}

@app.post("/reset/{session_id}")
async def reset_session(session_id: str):
    """Clear session data"""
    session_manager.clear_session(session_id)
    return {"message": f"Session {session_id} reset successfully"}

@app.get("/analytics/{session_id}", response_model=Analytics)
async def get_analytics(session_id: str):
    """Get conversation analytics for a session"""
    history = session_manager.get_conversation_history(session_id, limit=100)
    
    if not history:
        raise HTTPException(status_code=404, detail="No conversation history found")
    
    total_turns = len(history)
    stages = {}
    
    for turn in history:
        stage = turn.get("metadata", {}).get("stage", "UNKNOWN")
        stages[stage] = stages.get(stage, 0) + 1
    
    # Format conversation history
    formatted_history = [
        ConversationTurn(
            timestamp=turn.get("timestamp", ""),
            user_message=turn.get("user_message", ""),
            agent_response=turn.get("agent_response", ""),
            stage=turn.get("metadata", {}).get("stage", "UNKNOWN")
        )
        for turn in history[:10]  # Last 10 turns
    ]
    
    return Analytics(
        session_id=session_id,
        total_turns=total_turns,
        stages_visited=stages,
        conversation_history=formatted_history
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "firebase_connected": True
    }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Multi-Agent Sales Assistant API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/test/scenarios")
async def get_test_scenarios():
    """Get all test scenarios for evaluation"""
    try:
        with open('data/test_scenarios.json', 'r') as f:
            scenarios = json.load(f)
        return scenarios
    except FileNotFoundError:
        raise HTTPException(
            status_code=404, 
            detail="Test scenarios not found. Run: python scripts/generate_test_scenarios.py"
        )

@app.get("/products/search")
async def search_products_api(
    price_tier: str = "mid_range",
    category: Optional[str] = None,
    limit: int = 10
):
    """Search products in catalog"""
    try:
        query = session_manager.db.collection('products')
        
        if price_tier:
            query = query.where('price_tier', '==', price_tier)
        if category:
            query = query.where('category', '==', category)
        
        products = []
        for doc in query.limit(limit).stream():
            product = doc.to_dict()
            products.append(product)
        
        return {
            "total": len(products),
            "products": products
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)