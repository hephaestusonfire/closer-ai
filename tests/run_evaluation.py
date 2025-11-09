"""
Run evaluation tests against Closer AI using test scenarios
"""
import requests
import json
import time
from pathlib import Path
from typing import Dict, Any, List

BASE_URL = "http://localhost:8000"

class CloserAIEvaluator:
    """Evaluate Closer AI against test scenarios"""
    
    def __init__(self):
        self.results = []
        
        # Load test scenarios
        with open('data/test_scenarios.json', 'r') as f:
            data = json.load(f)
            self.scenarios = data['scenarios']
    
    def run_scenario(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Run a single test scenario"""
        print(f"\n{'='*60}")
        print(f"Running: {scenario['name']}")
        print(f"{'='*60}")
        
        session_id = None
        conversation_log = []
        
        for turn_data in scenario['conversation_flow']:
            turn_num = turn_data['turn']
            user_message = turn_data['user_message']
            
            print(f"\nTurn {turn_num}:")
            print(f"User: {user_message}")
            
            # Send to API
            try:
                response = requests.post(
                    f"{BASE_URL}/chat",
                    json={
                        "session_id": session_id,
                        "user_id": f"test_user_{scenario['id']}",
                        "message": user_message
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    session_id = data['session_id']
                    agent_response = data['response']
                    current_stage = data['current_stage']
                    
                    print(f"Agent: {agent_response[:200]}...")
                    print(f"Stage: {current_stage}")
                    
                    # Log conversation
                    conversation_log.append({
                        'turn': turn_num,
                        'user': user_message,
                        'agent': agent_response,
                        'stage': current_stage,
                        'expected_stage': turn_data['expected_stage'],
                        'stage_match': current_stage == turn_data['expected_stage']
                    })
                    
                    time.sleep(2)  # Pause between turns
                else:
                    print(f"Error: {response.status_code}")
                    conversation_log.append({
                        'turn': turn_num,
                        'error': f"HTTP {response.status_code}"
                    })
                    
            except Exception as e:
                print(f"Error: {e}")
                conversation_log.append({
                    'turn': turn_num,
                    'error': str(e)
                })
        
        # Evaluate results
        evaluation = self.evaluate_scenario(scenario, conversation_log)
        
        return {
            'scenario_id': scenario['id'],
            'scenario_name': scenario['name'],
            'conversation_log': conversation_log,
            'evaluation': evaluation
        }
    
    def evaluate_scenario(
        self, 
        scenario: Dict[str, Any], 
        conversation_log: List[Dict]
    ) -> Dict[str, Any]:
        """Evaluate scenario results"""
        
        total_turns = len(conversation_log)
        stage_matches = sum(1 for turn in conversation_log if turn.get('stage_match', False))
        
        evaluation = {
            'total_turns': total_turns,
            'expected_turns': scenario['expected_turns'],
            'stage_accuracy': stage_matches / total_turns if total_turns > 0 else 0,
            'completed': total_turns == len(scenario['conversation_flow']),
            'success_criteria_met': []
        }
        
        # Check success criteria (simplified)
        for criterion in scenario['success_criteria']:
            # Simple keyword checking (enhance with actual validation)
            met = any(
                criterion.lower() in turn.get('agent', '').lower() 
                for turn in conversation_log
            )
            evaluation['success_criteria_met'].append({
                'criterion': criterion,
                'met': met
            })
        
        return evaluation
    
    def run_all_scenarios(self):
        """Run all test scenarios"""
        print("\n" + "="*60)
        print("Closer AI - Evaluation Suite")
        print(f"Running {len(self.scenarios)} test scenarios")
        print("="*60)
        
        for scenario in self.scenarios:
            result = self.run_scenario(scenario)
            self.results.append(result)
            time.sleep(3)  # Pause between scenarios
        
        self.generate_report()
    
    def generate_report(self):
        """Generate evaluation report"""
        print("\n" + "="*60)
        print("EVALUATION REPORT")
        print("="*60)
        
        total_scenarios = len(self.results)
        completed_scenarios = sum(1 for r in self.results if r['evaluation']['completed'])
        
        avg_stage_accuracy = sum(
            r['evaluation']['stage_accuracy'] 
            for r in self.results
        ) / total_scenarios if total_scenarios > 0 else 0
        
        print(f"\nOverall Results:")
        print(f"  Scenarios Run: {total_scenarios}")
        print(f"  Completed: {completed_scenarios}/{total_scenarios}")
        print(f"  Average Stage Accuracy: {avg_stage_accuracy*100:.1f}%")
        
        print(f"\nDetailed Results:")
        for result in self.results:
            print(f"\n  {result['scenario_name']}:")
            print(f"    Turns: {result['evaluation']['total_turns']}")
            print(f"    Stage Accuracy: {result['evaluation']['stage_accuracy']*100:.1f}%")
            print(f"    Success Criteria Met: {sum(1 for c in result['evaluation']['success_criteria_met'] if c['met'])}/{len(result['evaluation']['success_criteria_met'])}")
        
        # Save report
        report_path = Path('data/processed/evaluation_report.json')
        with open(report_path, 'w') as f:
            json.dump({
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'summary': {
                    'total_scenarios': total_scenarios,
                    'completed': completed_scenarios,
                    'avg_stage_accuracy': avg_stage_accuracy
                },
                'results': self.results
            }, f, indent=2)
        
        print(f"\n✓ Full report saved to {report_path}")

def main():
    # Check if API is running
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print("❌ API is not responding. Start with: python api/main.py")
            return
    except:
        print("❌ Cannot connect to API. Start with: python api/main.py")
        return
    
    # Run evaluation
    evaluator = CloserAIEvaluator()
    evaluator.run_all_scenarios()

if __name__ == "__main__":
    main()
