from typing import Annotated, Literal, TypedDict, List, Dict, Optional
from langgraph.graph import MessagesState

class SalesState(MessagesState):
    """Extended state for sales conversation"""
    
    # Sales stage tracking
    current_stage: Literal[
        "GREETING",
        "DISCOVERY", 
        "NEEDS_ANALYSIS",
        "RECOMMENDATION",
        "OBJECTION_HANDLING",
        "CLOSING"
    ]
    
    # SPIN framework data
    situation: Dict[str, str]
    problems: List[str]
    implications: List[str]
    needs: List[str]
    
    # Customer data
    customer_segment: str
    budget_range: str
    pain_points: List[str]
    
    # Session data
    session_id: str
    user_id: str
    interaction_count: int
    
    # Product recommendations
    recommended_products: List[str]
    objections_handled: List[str]