"""Rule-based code quality checks."""

import ast
import re
from typing import List, Dict


class RuleBasedChecker:
    """Performs rule-based checks on Python code."""
    
    def __init__(self):
        self.issues = []
    
    def check_all(self, code: str) -> List[Dict]:
        """Run all rule-based checks."""
        self.issues = []
        
        try:
            tree = ast.parse(code)
            
            self.check_unused_variables(tree, code)
            self.check_long_functions(tree)
            self.check_missing_error_handling(tree)
            self.check_bad_naming(tree)
            self.check_duplicate_code(code)
            self.check_missing_docstrings(tree)
            
        except SyntaxError as e:
            self.issues.append({
                'line': e.lineno,
                'issue': f'Syntax Error: {e.msg}',
                'severity': 'High',
                'type': 'syntax'
            })
        
        return self.issues
    
    def check_unused_variables(self, tree: ast.AST, code: str):
        """Check for unused variables."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Get all assigned variables
                assigned = set()
                used = set()
                
                for child in ast.walk(node):
                    if isinstance(child, ast.Name):
                        if isinstance(child.ctx, ast.Store):
                            assigned.add(child.id)
                        elif isinstance(child.ctx, ast.Load):
                            used.add(child.id)
                
                # Find unused
                unused = assigned - used
                for var in unused:
                    if not var.startswith('_'):  # Ignore intentionally unused
                        self.issues.append({
                            'line': node.lineno,
                            'issue': f'Unused variable: {var}',
                            'severity': 'Low',
                            'type': 'unused_variable'
                        })
    
    def check_long_functions(self, tree: ast.AST):
        """Check for functions longer than 50 lines."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if hasattr(node, 'end_lineno'):
                    length = node.end_lineno - node.lineno
                    if length > 50:
                        self.issues.append({
                            'line': node.lineno,
                            'issue': f'Function "{node.name}" is too long ({length} lines). Consider breaking it down.',
                            'severity': 'Medium',
                            'type': 'long_function'
                        })
    
    def check_missing_error_handling(self, tree: ast.AST):
        """Check for functions without try-except blocks."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                has_try = any(isinstance(child, ast.Try) for child in ast.walk(node))
                
                # Check if function has risky operations
                has_risky_ops = False
                for child in ast.walk(node):
                    if isinstance(child, (ast.Call)):
                        # Check for file operations, network calls, etc.
                        if isinstance(child.func, ast.Name):
                            if child.func.id in ['open', 'read', 'write']:
                                has_risky_ops = True
                                break
                
                if has_risky_ops and not has_try:
                    self.issues.append({
                        'line': node.lineno,
                        'issue': f'Function "{node.name}" performs risky operations without error handling',
                        'severity': 'High',
                        'type': 'missing_error_handling'
                    })
    
    def check_bad_naming(self, tree: ast.AST):
        """Check for bad naming conventions."""
        for node in ast.walk(tree):
            # Check function names
            if isinstance(node, ast.FunctionDef):
                if not re.match(r'^[a-z_][a-z0-9_]*$', node.name):
                    self.issues.append({
                        'line': node.lineno,
                        'issue': f'Function name "{node.name}" should use snake_case',
                        'severity': 'Low',
                        'type': 'bad_naming'
                    })
                
                # Check for single letter names (except common ones)
                if len(node.name) == 1 and node.name not in ['i', 'j', 'k', 'x', 'y', 'z']:
                    self.issues.append({
                        'line': node.lineno,
                        'issue': f'Function name "{node.name}" is too short. Use descriptive names.',
                        'severity': 'Low',
                        'type': 'bad_naming'
                    })
            
            # Check class names
            if isinstance(node, ast.ClassDef):
                if not re.match(r'^[A-Z][a-zA-Z0-9]*$', node.name):
                    self.issues.append({
                        'line': node.lineno,
                        'issue': f'Class name "{node.name}" should use PascalCase',
                        'severity': 'Low',
                        'type': 'bad_naming'
                    })
    
    def check_duplicate_code(self, code: str):
        """Check for duplicate code blocks."""
        lines = code.split('\n')
        seen_blocks = {}
        
        # Check for duplicate 3-line blocks
        for i in range(len(lines) - 2):
            block = '\n'.join(lines[i:i+3]).strip()
            if len(block) > 20:  # Ignore very short blocks
                if block in seen_blocks:
                    self.issues.append({
                        'line': i + 1,
                        'issue': f'Duplicate code block found (also at line {seen_blocks[block]})',
                        'severity': 'Medium',
                        'type': 'duplicate_code'
                    })
                else:
                    seen_blocks[block] = i + 1
    
    def check_missing_docstrings(self, tree: ast.AST):
        """Check for missing docstrings."""
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                docstring = ast.get_docstring(node)
                if not docstring:
                    node_type = 'Function' if isinstance(node, ast.FunctionDef) else 'Class'
                    self.issues.append({
                        'line': node.lineno,
                        'issue': f'{node_type} "{node.name}" is missing a docstring',
                        'severity': 'Low',
                        'type': 'missing_docstring'
                    })


def run_rule_checks(code: str) -> List[Dict]:
    """
    Run all rule-based checks on code.
    
    Args:
        code: Python code to check
    
    Returns:
        List of issues found
    """
    checker = RuleBasedChecker()
    return checker.check_all(code)

# Made with Bob
