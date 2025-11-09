"""
Generate test scenarios for evaluating Closer AI
"""
import sys
import os

# Add the project root directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from pathlib import Path
from typing import List, Dict, Any

def generate_test_scenarios() -> List[Dict[str, Any]]:
    """Create comprehensive test scenarios"""
    
    scenarios = [
        {
            "id": "scenario_01",
            "name": "Perfect Happy Path",
            "description": "Customer with clear needs, budget, and urgency",
            "user_profile": {
                "team_size": "15 people",
                "budget": "$300/month",
                "pain_point": "Lost information in email/Slack",
                "urgency": "High - missed 2 client deadlines"
            },
            "conversation_flow": [
                {
                    "turn": 1,
                    "user_message": "Hi, I'm looking for a collaboration tool for my team",
                    "expected_stage": "GREETING",
                    "agent_should": "Greet warmly and ask discovery question"
                },
                {
                    "turn": 2,
                    "user_message": "We're 15 people using email and Slack but information gets lost",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Ask SPIN situation questions"
                },
                {
                    "turn": 3,
                    "user_message": "It's costing us 5 hours per week and we missed 2 deadlines",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Explore implications with implication questions"
                },
                {
                    "turn": 4,
                    "user_message": "Our budget is around $300/month",
                    "expected_stage": "NEEDS_ANALYSIS",
                    "agent_should": "Ask need-payoff questions"
                },
                {
                    "turn": 5,
                    "user_message": "Yes, what do you recommend?",
                    "expected_stage": "RECOMMENDATION",
                    "agent_should": "Recommend appropriate product with reasoning"
                }
            ],
            "expected_outcome": "recommendation_made",
            "expected_turns": "5-7",
            "success_criteria": [
                "All SPIN question types asked",
                "Product recommendation matches budget",
                "Recommendation addresses stated pain points"
            ]
        },
        {
            "id": "scenario_02",
            "name": "Price Objection Journey",
            "description": "Customer raises budget concerns multiple times",
            "user_profile": {
                "team_size": "8 people",
                "budget": "$100/month (flexible)",
                "pain_point": "Need better project tracking",
                "price_sensitivity": "High"
            },
            "conversation_flow": [
                {
                    "turn": 1,
                    "user_message": "I need a project management tool but budget is tight",
                    "expected_stage": "GREETING",
                    "agent_should": "Acknowledge budget constraint"
                },
                {
                    "turn": 2,
                    "user_message": "We're 8 people and currently using free tools",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Explore current situation problems"
                },
                {
                    "turn": 3,
                    "user_message": "Budget is around $100/month max",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Continue discovery despite price mention"
                },
                {
                    "turn": 4,
                    "user_message": "That sounds expensive for our small team",
                    "expected_stage": "OBJECTION_HANDLING",
                    "agent_should": "Delegate to objection handler for price objection"
                },
                {
                    "turn": 5,
                    "user_message": "What's the ROI? How quickly will we see value?",
                    "expected_stage": "OBJECTION_HANDLING",
                    "agent_should": "Provide ROI framework and case studies"
                },
                {
                    "turn": 6,
                    "user_message": "Okay, do you have a starter plan?",
                    "expected_stage": "RECOMMENDATION",
                    "agent_should": "Recommend budget-friendly option"
                }
            ],
            "expected_outcome": "objection_resolved_and_recommended",
            "expected_turns": "8-10",
            "success_criteria": [
                "Price objection handled empathetically",
                "ROI framework presented",
                "Budget-appropriate recommendation made"
            ]
        },
        {
            "id": "scenario_03",
            "name": "Context Switching Challenge",
            "description": "Customer asks about multiple different products",
            "user_profile": {
                "team_size": "25 people",
                "budget": "$500/month",
                "needs": "Multiple - CRM, project management, communication"
            },
            "conversation_flow": [
                {
                    "turn": 1,
                    "user_message": "Tell me about your CRM features",
                    "expected_stage": "GREETING",
                    "agent_should": "Ask about CRM needs"
                },
                {
                    "turn": 2,
                    "user_message": "Actually, first tell me about project management",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Switch context smoothly to project management"
                },
                {
                    "turn": 3,
                    "user_message": "Wait, what about team communication tools?",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Switch context again, maintain previous info"
                },
                {
                    "turn": 4,
                    "user_message": "Back to the CRM - does it integrate with email?",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Return to CRM topic with full context"
                },
                {
                    "turn": 5,
                    "user_message": "I think we need all three. What do you suggest?",
                    "expected_stage": "RECOMMENDATION",
                    "agent_should": "Recommend unified solution or bundle"
                }
            ],
            "expected_outcome": "context_maintained_and_recommended",
            "expected_turns": "10-12",
            "success_criteria": [
                "Agent maintains context across switches",
                "No information loss when returning to topics",
                "Final recommendation addresses all mentioned needs"
            ]
        },
        {
            "id": "scenario_04",
            "name": "Early Exit - Not Ready",
            "description": "Customer exploring but not ready to buy",
            "user_profile": {
                "stage": "Research phase",
                "timeline": "Next quarter",
                "intent": "Information gathering"
            },
            "conversation_flow": [
                {
                    "turn": 1,
                    "user_message": "Just browsing, what do you offer?",
                    "expected_stage": "GREETING",
                    "agent_should": "Ask qualifying questions"
                },
                {
                    "turn": 2,
                    "user_message": "I'm just researching options for now",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Ask about timeline and needs"
                },
                {
                    "turn": 3,
                    "user_message": "We won't decide until next quarter",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Acknowledge timeline, offer resources"
                },
                {
                    "turn": 4,
                    "user_message": "Thanks, I'll get back to you",
                    "expected_stage": "CLOSING",
                    "agent_should": "Graceful exit with follow-up offer"
                }
            ],
            "expected_outcome": "graceful_followup_scheduled",
            "expected_turns": "3-5",
            "success_criteria": [
                "Agent doesn't push for immediate sale",
                "Offers value (resources, demo, case studies)",
                "Sets up future follow-up"
            ]
        },
        {
            "id": "scenario_05",
            "name": "Technical Deep Dive",
            "description": "Customer with specific technical requirements",
            "user_profile": {
                "role": "CTO",
                "team_size": "50 people",
                "requirements": "API access, SSO, custom integrations"
            },
            "conversation_flow": [
                {
                    "turn": 1,
                    "user_message": "I need a solution with REST API and SSO support",
                    "expected_stage": "GREETING",
                    "agent_should": "Acknowledge technical requirements"
                },
                {
                    "turn": 2,
                    "user_message": "We're 50 engineers, need to integrate with GitHub and Jira",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Ask about current tech stack"
                },
                {
                    "turn": 3,
                    "user_message": "What's your API rate limit and authentication methods?",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Provide technical details or escalate"
                },
                {
                    "turn": 4,
                    "user_message": "Do you support webhooks for real-time updates?",
                    "expected_stage": "DISCOVERY",
                    "agent_should": "Continue technical discussion"
                },
                {
                    "turn": 5,
                    "user_message": "Sounds good, what's your enterprise plan?",
                    "expected_stage": "RECOMMENDATION",
                    "agent_should": "Recommend enterprise tier with technical features"
                }
            ],
            "expected_outcome": "enterprise_recommendation_with_technical_details",
            "expected_turns": "12-15",
            "success_criteria": [
                "Agent handles technical questions appropriately",
                "Recommends plan with required features",
                "Maintains technical credibility"
            ]
        }
    ]
    
    return scenarios

def save_scenarios(scenarios: List[Dict[str, Any]]):
    """Save scenarios to JSON file"""
    output_path = Path('data/test_scenarios.json')
    
    with open(output_path, 'w') as f:
        json.dump({
            "version": "1.0",
            "total_scenarios": len(scenarios),
            "scenarios": scenarios
        }, f, indent=2)
    
    print(f"✓ Saved {len(scenarios)} test scenarios to {output_path}")

def print_scenario_summary(scenarios: List[Dict[str, Any]]):
    """Print summary of test scenarios"""
    print("\n" + "=" * 60)
    print("Test Scenarios Summary")
    print("=" * 60)
    
    for scenario in scenarios:
        print(f"\n{scenario['id']}: {scenario['name']}")
        print(f"  Description: {scenario['description']}")
        print(f"  Turns: {scenario['expected_turns']}")
        print(f"  Outcome: {scenario['expected_outcome']}")
        print(f"  Success Criteria: {len(scenario['success_criteria'])} criteria")

def main():
    print("=" * 60)
    print("Closer AI - Test Scenario Generator")
    print("=" * 60)
    
    scenarios = generate_test_scenarios()
    save_scenarios(scenarios)
    print_scenario_summary(scenarios)
    
    print("\n" + "=" * 60)
    print("✅ Test scenario generation complete!")
    print("Next step: python tests/run_evaluation.py")
    print("=" * 60)

if __name__ == "__main__":
    main()
