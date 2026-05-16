"""Evaluation Agent with multi-agent consensus logic."""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import os
from collections import defaultdict
from prompts.agent_prompts import EVALUATION_PROMPT


class EvaluatorAgent:
    """Agent for evaluating and building consensus from all findings."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
    
    def evaluate(self, bug_findings: list, optimization_findings: list, 
                 standards_findings: list, rule_issues: list) -> dict:
        """
        Evaluate all findings and build consensus.
        
        Args:
            bug_findings: Findings from bug detector
            optimization_findings: Findings from optimizer
            standards_findings: Findings from standards checker
            rule_issues: Issues from rule-based checks
        
        Returns:
            Final evaluation report with confidence scores
        """
        # Combine all findings
        all_findings = (
            bug_findings + optimization_findings + 
            standards_findings + rule_issues
        )
        
        if not all_findings:
            return {
                'total_issues': 0,
                'severity_counts': {'High': 0, 'Medium': 0, 'Low': 0},
                'confidence_scores': {},
                'quality_score': 100,
                'summary': 'No issues found. Code is in excellent condition!'
            }
        
        # Multi-agent consensus logic
        consensus_findings = self._build_consensus(all_findings)
        
        # Calculate severity counts
        severity_counts = self._count_by_severity(consensus_findings)
        
        # Calculate quality score
        quality_score = self._calculate_quality_score(severity_counts, len(all_findings))
        
        # Get LLM evaluation
        llm_summary = self._get_llm_evaluation(consensus_findings)
        
        return {
            'total_issues': len(consensus_findings),
            'severity_counts': severity_counts,
            'confidence_scores': {f['issue'][:50]: f['confidence'] for f in consensus_findings},
            'quality_score': quality_score,
            'summary': llm_summary,
            'findings': consensus_findings
        }
    
    def _build_consensus(self, findings: list) -> list:
        """
        Build consensus by identifying duplicate issues from multiple agents.
        Increases confidence when multiple agents detect the same issue.
        """
        # Group similar issues
        issue_groups = defaultdict(list)
        
        for finding in findings:
            # Create a key based on line number and issue type
            key = (finding.get('line', 0), finding.get('type', 'unknown'))
            issue_groups[key].append(finding)
        
        consensus_findings = []
        
        for key, group in issue_groups.items():
            if len(group) == 1:
                # Single agent found this issue
                finding = group[0]
                finding['confidence'] = 'Medium'
                finding['detected_by'] = [finding.get('agent', 'Unknown')]
                consensus_findings.append(finding)
            else:
                # Multiple agents found similar issue - HIGH CONFIDENCE
                # Merge the findings
                merged = group[0].copy()
                agents = [f.get('agent', 'Unknown') for f in group]
                merged['confidence'] = 'High'  # Multiple agents agree!
                merged['detected_by'] = agents
                merged['issue'] = f"{merged.get('issue', 'Issue')} (Detected by {len(agents)} agents)"
                
                # Upgrade severity if multiple agents found it
                if len(agents) >= 2:
                    if merged.get('severity') == 'Low':
                        merged['severity'] = 'Medium'
                    elif merged.get('severity') == 'Medium':
                        merged['severity'] = 'High'
                
                consensus_findings.append(merged)
        
        return consensus_findings
    
    def _count_by_severity(self, findings: list) -> dict:
        """Count findings by severity level."""
        counts = {'High': 0, 'Medium': 0, 'Low': 0}
        for finding in findings:
            severity = finding.get('severity', 'Low')
            if severity in counts:
                counts[severity] += 1
        return counts
    
    def _calculate_quality_score(self, severity_counts: dict, total_issues: int) -> int:
        """
        Calculate overall code quality score (0-100).
        
        Formula:
        - Start with 100
        - Subtract 20 for each High severity issue
        - Subtract 10 for each Medium severity issue
        - Subtract 5 for each Low severity issue
        - Minimum score is 0
        """
        score = 100
        score -= severity_counts['High'] * 20
        score -= severity_counts['Medium'] * 10
        score -= severity_counts['Low'] * 5
        return max(0, score)
    
    def _get_llm_evaluation(self, findings: list) -> str:
        """Get LLM's evaluation summary."""
        if not findings:
            return "Code is in excellent condition!"
        
        # Prepare findings summary for LLM
        summary_text = f"Total issues: {len(findings)}\n\n"
        for i, finding in enumerate(findings[:10], 1):  # Top 10 issues
            summary_text += f"{i}. [{finding.get('severity', 'Low')}] {finding.get('issue', 'Issue')}\n"
        
        messages = [
            SystemMessage(content=EVALUATION_PROMPT),
            HumanMessage(content=f"Evaluate these code review findings:\n\n{summary_text}")
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content
        except:
            return f"Found {len(findings)} issues across different severity levels."

# Made with Bob
