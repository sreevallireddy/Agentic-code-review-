"""Code Optimization Agent."""

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import os
from prompts.agent_prompts import CODE_OPTIMIZATION_PROMPT


class OptimizerAgent:
    """Agent for suggesting code optimizations."""
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0,
            openai_api_key=os.getenv("OPENAI_API_KEY")
        )
    
    def analyze(self, code: str) -> list:
        """
        Analyze code for optimization opportunities.
        
        Args:
            code: Python code to analyze
        
        Returns:
            List of optimization findings
        """
        messages = [
            SystemMessage(content=CODE_OPTIMIZATION_PROMPT),
            HumanMessage(content=f"Analyze this Python code for optimizations:\n\n```python\n{code}\n```")
        ]
        
        response = self.llm.invoke(messages)
        findings = self._parse_response(response.content)
        return findings
    
    def _parse_response(self, response: str) -> list:
        """Parse LLM response into structured findings."""
        if "well optimized" in response.lower() or "no optimization" in response.lower():
            return []
        
        findings = []
        lines = response.split('\n')
        
        current_finding = {}
        for line in lines:
            line = line.strip()
            if not line:
                if current_finding:
                    findings.append(current_finding)
                    current_finding = {}
                continue
            
            # Parse line number
            if 'line' in line.lower() and ':' in line:
                try:
                    line_num = int(''.join(filter(str.isdigit, line.split(':')[0])))
                    current_finding['line'] = line_num
                except:
                    pass
            
            # Parse severity
            if 'severity' in line.lower():
                if 'high' in line.lower():
                    current_finding['severity'] = 'High'
                elif 'medium' in line.lower():
                    current_finding['severity'] = 'Medium'
                else:
                    current_finding['severity'] = 'Low'
            
            # Collect description
            if 'issue' in line.lower() or 'optimization' in line.lower():
                current_finding['issue'] = line.split(':', 1)[-1].strip()
            elif current_finding and 'issue' not in current_finding:
                current_finding['issue'] = line
            
            current_finding['type'] = 'optimization'
            current_finding['agent'] = 'Optimizer'
        
        if current_finding:
            findings.append(current_finding)
        
        return findings

# Made with Bob
