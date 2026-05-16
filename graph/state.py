"""State definition for LangGraph workflow."""

from typing import TypedDict, List, Dict, Annotated
from operator import add


class CodeReviewState(TypedDict):
    """State that flows through the LangGraph workflow."""
    
    # Input
    code: str
    
    # Rule-based findings
    rule_issues: Annotated[List[Dict], add]
    
    # Agent findings
    bug_findings: Annotated[List[Dict], add]
    optimization_findings: Annotated[List[Dict], add]
    standards_findings: Annotated[List[Dict], add]
    
    # Evaluation results
    final_report: Dict
    confidence_scores: Dict
    severity_counts: Dict
    
    # Metadata
    total_issues: int
    quality_score: int

# Made with Bob
