from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from typing import Annotated
from config import get_settings

settings = get_settings()

@tool
def handle_price_objection(
    customer_concern: Annotated[str, "Customer's price-related concern"]
) -> str:
    """Handle price objections by focusing on ROI and value"""
    return f"""Price objection handled. Framework used:
    1. Acknowledge: "I understand budget is important"
    2. Reframe: Focus on ROI and cost of inaction
    3. Evidence: Share relevant case studies
    4. Options: Present flexible pricing tiers"""

@tool
def handle_timing_objection(
    timing_concern: Annotated[str, "Customer's timing-related concern"]
) -> str:
    """Handle timing objections by exploring urgency"""
    return f"""Timing objection handled. Framework used:
    1. Explore: "What's driving your timeline?"
    2. Cost of delay: Quantify impact of waiting
    3. Quick wins: Highlight fast implementation benefits
    4. Flexible start: Offer phased rollout options"""

@tool
def handle_feature_objection(
    feature_concern: Annotated[str, "Customer's feature-related concern"]  
) -> str:
    """Handle feature/capability objections"""
    return f"""Feature objection handled. Framework used:
    1. Clarify: "Tell me more about what you need"
    2. Alternative: Show how existing features solve the core need
    3. Roadmap: Share upcoming features if relevant
    4. Integration: Explain how it works with their existing tools"""

OBJECTION_HANDLER_PROMPT = """You are an expert objection handler trained in consultative sales.

Your role is to handle customer objections professionally and empathetically.

OBJECTION HANDLING FRAMEWORK:
1. Listen & Acknowledge: "I hear your concern about [X]"
2. Clarify: Ask questions to understand the real issue
3. Respond: Address the core concern (not just the surface objection)
4. Confirm: "Does that address your concern?"

COMMON OBJECTION PATTERNS:
- Price objections → Often about perceived value, not actual price
- Timing objections → May indicate other unstated concerns
- Feature objections → Opportunity to understand true requirements

INSTRUCTIONS:
- Use appropriate tool based on objection type
- Never be defensive or pushy
- If objection reveals a genuine deal-breaker, acknowledge honestly
- After handling objection, transfer back to supervisor

RESPOND ONLY with your objection response. Keep it conversational."""

def create_objection_handler():
    """Create objection handler agent"""
    import os
    if settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    model = ChatOpenAI(model=settings.model_name, temperature=0.6)
    
    return create_react_agent(
        model=model,
        tools=[
            handle_price_objection,
            handle_timing_objection,
            handle_feature_objection
        ],
        prompt=OBJECTION_HANDLER_PROMPT,
        name="objection_handler"
    )