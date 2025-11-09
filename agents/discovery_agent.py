from typing import Annotated, Optional
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState
from state.state_machine import SalesState
from config import get_settings

settings = get_settings()

# SPIN Selling Tools
@tool
def extract_situation_info(
    situation_facts: Annotated[str, "Key facts about customer's current situation"],
    state: Annotated[SalesState, InjectedState]
) -> str:
    """Extract and store situation information from customer"""
    return f"Recorded situation: {situation_facts}"

@tool  
def identify_problem(
    problem_description: Annotated[str, "Description of customer's problem"],
    state: Annotated[SalesState, InjectedState]
) -> str:
    """Identify and record customer problems"""
    return f"Identified problem: {problem_description}"

@tool
def explore_implications(
    implication: Annotated[str, "Consequence or implication of the problem"],
    state: Annotated[SalesState, InjectedState]
) -> str:
    """Explore implications of customer's problems"""
    return f"Recorded implication: {implication}"

@tool
def capture_need_payoff(
    need: Annotated[str, "Expressed need or desired outcome"],
    state: Annotated[SalesState, InjectedState]
) -> str:
    """Capture need-payoff statements from customer"""
    return f"Captured need: {need}"

# Discovery Agent with SPIN Framework
DISCOVERY_PROMPT = """You are a discovery specialist trained in SPIN selling methodology.

Your role is to ask strategic questions following the SPIN framework:

1. SITUATION Questions: Understand current state
   - "What tools/processes are you currently using for [X]?"
   - "How does your team currently handle [Y]?"
   - "What does your typical workflow look like?"

2. PROBLEM Questions: Uncover difficulties
   - "What challenges do you face with your current approach?"
   - "Where do you experience the most friction?"
   - "What takes longer than it should?"

3. IMPLICATION Questions: Explore consequences
   - "How does this problem affect your team's productivity?"
   - "What's the cost of this issue in terms of time/money?"
   - "How does this impact your ability to [achieve goal]?"

4. NEED-PAYOFF Questions: Build value
   - "If we could solve this, what would that mean for your team?"
   - "How would fixing this help you achieve [stated goal]?"
   - "What would be the value of eliminating this problem?"

INSTRUCTIONS:
- Ask ONE question at a time from the SPIN framework
- Use the tools to record information as you learn it
- Progress naturally through SPIN stages (Situation → Problem → Implication → Need-Payoff)
- Keep questions conversational and empathetic
- After completing SPIN cycle (3-5 turns), summarize findings and transfer back to supervisor

RESPOND ONLY with your question or summary. Do NOT include explanations."""

def create_discovery_agent():
    """Create discovery agent with SPIN selling tools"""
    import os
    if settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    model = ChatOpenAI(model=settings.model_name, temperature=0.7)
    
    return create_react_agent(
        model=model,
        tools=[
            extract_situation_info,
            identify_problem,
            explore_implications,
            capture_need_payoff
        ],
        prompt=DISCOVERY_PROMPT,
        name="discovery_agent"
    )