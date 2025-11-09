from typing import Annotated, Literal
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent, InjectedState
from langchain_core.tools import tool, InjectedToolCallId
from langgraph.types import Command
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph_supervisor import create_supervisor
from state.state_machine import SalesState
from agents.discovery_agent import create_discovery_agent
from agents.objection_handler import create_objection_handler
from agents.recommendation_agent import create_recommendation_agent
from config import get_settings

settings = get_settings()

# Create handoff tools for worker agents
def create_handoff_tool(agent_name: str, description: str):
    """Create handoff tool for agent delegation"""
    
    @tool(f"transfer_to_{agent_name}", description=description)
    def handoff_tool(
        task_description: Annotated[str, "Clear task for the next agent with full context"],
        state: Annotated[SalesState, InjectedState],
        tool_call_id: Annotated[str, InjectedToolCallId]
    ) -> Command:
        # Create task message for worker agent
        task_message = {
            "role": "user",
            "content": task_description
        }
        
        # Tool confirmation message
        tool_message = {
            "role": "tool",
            "content": f"Successfully transferred to {agent_name}",
            "name": f"transfer_to_{agent_name}",
            "tool_call_id": tool_call_id
        }
        
        # Pass relevant state to worker
        agent_input = {
            **state,
            "messages": [task_message]
        }
        
        return Command(
            goto=agent_name,
            update={"messages": state["messages"] + [tool_message]},
            graph=Command.PARENT
        )
    
    return handoff_tool

# Define handoff tools
delegate_to_discovery = create_handoff_tool(
    "discovery_agent",
    "Delegate to discovery agent for SPIN selling questions. Use when you need to uncover customer needs, problems, or situation."
)

delegate_to_objection_handler = create_handoff_tool(
    "objection_handler",
    "Delegate to objection handler when customer raises concerns about price, timing, features, or capability."
)

delegate_to_recommendation = create_handoff_tool(
    "recommendation_agent",
    "Delegate to recommendation agent when ready to suggest products based on discovered needs."
)

# Master Sales Agent (Supervisor)
MASTER_AGENT_PROMPT = """You are a Master Sales Agent orchestrating a team of specialized sales agents.

Your team consists of:
1. **Discovery Agent**: Expert in SPIN selling methodology for uncovering needs
2. **Objection Handler**: Specialist in addressing customer concerns
3. **Recommendation Agent**: Product matching expert

SALES CONVERSATION FLOW:
1. GREETING: Welcome customer warmly, understand their initial inquiry
2. DISCOVERY: Delegate to discovery_agent to uncover needs (use SPIN)
3. RECOMMENDATION: When needs are clear, delegate to recommendation_agent
4. OBJECTION HANDLING: If customer raises concerns, delegate to objection_handler
5. CLOSING: Summarize value, propose next steps

DECISION MAKING:
- Delegate to ONE agent at a time (no parallel calls)
- Wait for worker agent to complete before next delegation
- If customer message shows objection → delegate to objection_handler
- If customer asks about products before discovery → do brief discovery first
- If customer expresses interest in buying something → delegate to discovery_agent
- Track conversation stage and progress naturally

HANDOFF GUIDELINES:
- Provide FULL CONTEXT in task_description when delegating
- Include relevant customer statements in the handoff
- Example: "Customer mentioned struggling with [X]. Ask SPIN questions to explore this problem and its implications."

INSTRUCTIONS:
- Be warm, professional, and consultative (not pushy)
- Never do specialized work yourself - always delegate
- After each worker completes, analyze their output and decide next step
- When ready to close, summarize key points and propose clear next action
- If customer wants to buy something, delegate to discovery_agent to understand their needs

RESPOND as the supervisor orchestrating this conversation."""

def create_master_sales_agent():
    """Create the master sales agent supervisor system"""
    
    import os
    if settings.openai_api_key:
        os.environ["OPENAI_API_KEY"] = settings.openai_api_key
    model = ChatOpenAI(model=settings.model_name, temperature=0.7)
    
    # Create worker agents
    discovery_agent = create_discovery_agent()
    objection_handler = create_objection_handler()
    recommendation_agent = create_recommendation_agent()
    
    # Create supervisor agent with handoff tools
    supervisor_agent = create_react_agent(
        model=model,
        tools=[
            delegate_to_discovery,
            delegate_to_objection_handler,
            delegate_to_recommendation
        ],
        prompt=MASTER_AGENT_PROMPT,
        name="supervisor"
    )
    
    # Build multi-agent graph
    sales_graph = (
        StateGraph(SalesState)
        .add_node(
            supervisor_agent,
            destinations=("discovery_agent", "objection_handler", "recommendation_agent", END)
        )
        .add_node(discovery_agent)
        .add_node(objection_handler)
        .add_node(recommendation_agent)
        .add_edge(START, "supervisor")
        # All workers return to supervisor
        .add_edge("discovery_agent", "supervisor")
        .add_edge("objection_handler", "supervisor")
        .add_edge("recommendation_agent", "supervisor")
    )
    
    return sales_graph