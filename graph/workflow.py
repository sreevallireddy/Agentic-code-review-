"""LangGraph workflow for code review."""

from langgraph.graph import StateGraph, END
from graph.state import CodeReviewState
from agents.bug_detector import BugDetectorAgent
from agents.optimizer import OptimizerAgent
from agents.standards_checker import StandardsCheckerAgent
from agents.evaluator import EvaluatorAgent
from utils.rule_checker import run_rule_checks


def rule_check_node(state: CodeReviewState) -> CodeReviewState:
    """Node: Run rule-based checks."""
    print("🔍 Running rule-based checks...")
    rule_issues = run_rule_checks(state['code'])
    state['rule_issues'] = rule_issues
    print(f"   Found {len(rule_issues)} rule-based issues")
    return state


def bug_detection_node(state: CodeReviewState) -> CodeReviewState:
    """Node: Bug detection agent."""
    print("🐛 Running Bug Detection Agent...")
    agent = BugDetectorAgent()
    findings = agent.analyze(state['code'])
    state['bug_findings'] = findings
    print(f"   Found {len(findings)} potential bugs")
    return state


def optimization_node(state: CodeReviewState) -> CodeReviewState:
    """Node: Code optimization agent."""
    print("⚡ Running Optimization Agent...")
    agent = OptimizerAgent()
    findings = agent.analyze(state['code'])
    state['optimization_findings'] = findings
    print(f"   Found {len(findings)} optimization opportunities")
    return state


def standards_node(state: CodeReviewState) -> CodeReviewState:
    """Node: Coding standards agent."""
    print("📋 Running Standards Checker Agent...")
    agent = StandardsCheckerAgent()
    findings = agent.analyze(state['code'])
    state['standards_findings'] = findings
    print(f"   Found {len(findings)} standards issues")
    return state


def evaluation_node(state: CodeReviewState) -> CodeReviewState:
    """Node: Evaluation agent with consensus logic."""
    print("🎯 Running Evaluation Agent (Building Consensus)...")
    agent = EvaluatorAgent()
    
    evaluation = agent.evaluate(
        state.get('bug_findings', []),
        state.get('optimization_findings', []),
        state.get('standards_findings', []),
        state.get('rule_issues', [])
    )
    
    state['final_report'] = evaluation
    state['confidence_scores'] = evaluation['confidence_scores']
    state['severity_counts'] = evaluation['severity_counts']
    state['total_issues'] = evaluation['total_issues']
    state['quality_score'] = evaluation['quality_score']
    
    print(f"   Consensus built: {evaluation['total_issues']} total issues")
    print(f"   Quality Score: {evaluation['quality_score']}/100")
    
    return state


def create_workflow():
    """Create the LangGraph workflow."""
    workflow = StateGraph(CodeReviewState)
    
    # Add nodes
    workflow.add_node("rule_check", rule_check_node)
    workflow.add_node("bug_detection", bug_detection_node)
    workflow.add_node("optimization", optimization_node)
    workflow.add_node("standards", standards_node)
    workflow.add_node("evaluation", evaluation_node)
    
    # Define flow
    workflow.set_entry_point("rule_check")
    workflow.add_edge("rule_check", "bug_detection")
    workflow.add_edge("bug_detection", "optimization")
    workflow.add_edge("optimization", "standards")
    workflow.add_edge("standards", "evaluation")
    workflow.add_edge("evaluation", END)
    
    return workflow.compile()


def run_code_review(code: str) -> dict:
    """
    Run complete code review workflow.
    
    Args:
        code: Python code to review
    
    Returns:
        Final review report
    """
    print("\n" + "="*60)
    print("🚀 Starting AI Code Review System")
    print("="*60 + "\n")
    
    # Initialize state
    initial_state = {
        'code': code,
        'rule_issues': [],
        'bug_findings': [],
        'optimization_findings': [],
        'standards_findings': [],
        'final_report': {},
        'confidence_scores': {},
        'severity_counts': {},
        'total_issues': 0,
        'quality_score': 0
    }
    
    # Create and run workflow
    workflow = create_workflow()
    final_state = workflow.invoke(initial_state)
    
    print("\n" + "="*60)
    print("✅ Code Review Complete!")
    print("="*60 + "\n")
    
    return final_state

# Made with Bob
