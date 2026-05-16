# 🤖 AI Code Review System using LangGraph

A sophisticated multi-agent code review system powered by LangGraph and OpenAI that provides comprehensive Python code analysis through specialized AI agents working collaboratively.

## ✨ Features

- **Multi-Agent Architecture**: 4 specialized AI agents working together
- **LangGraph Workflow**: Stateful workflow orchestration
- **Rule-Based Checks**: Fast pre-analysis using AST parsing
- **Multi-Agent Consensus**: Confidence scoring when multiple agents detect same issues
- **Comprehensive Analysis**: Bugs, optimizations, and coding standards
- **Quality Scoring**: 0-100 score based on code quality
- **Beautiful CLI**: Rich terminal output with color-coded results

## 🏗️ Architecture

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                    Code Input                            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Rule-Based Checks (AST)                     │
│  • Unused variables  • Long functions                    │
│  • Missing docstrings • Bad naming                       │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│           Multi-Agent Analysis (Parallel)                │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Bug Detector │  │  Optimizer   │  │   Standards  │ │
│  │    Agent     │  │    Agent     │  │    Agent     │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│            Evaluation Agent (Consensus)                  │
│  • Merge findings  • Calculate confidence                │
│  • Assign severity • Generate quality score              │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  Final Report                            │
│  • Total issues  • Severity breakdown                    │
│  • Quality score • Detailed findings                     │
└─────────────────────────────────────────────────────────┘
```

### Agent Responsibilities

| Agent | Focus Areas | Output |
|-------|-------------|--------|
| **Bug Detector** | Logical errors, runtime issues, None references | Bug findings with severity |
| **Optimizer** | Algorithm efficiency, data structures, performance | Optimization suggestions |
| **Standards Checker** | PEP 8, naming conventions, docstrings | Standards violations |
| **Evaluator** | Multi-agent consensus, confidence scoring | Final consolidated report |

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
cd agentic-code-review-langgraph

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file:

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:

```
OPENAI_API_KEY=your_api_key_here
```

### 3. Run Code Review

```bash
python main.py
```

Then paste your Python code and press `Ctrl+D` (Unix) or `Ctrl+Z` (Windows) when done.

## 📖 Usage Examples

### Example 1: Review from CLI

```bash
python main.py
```

Paste your code:
```python
def calculate_average(numbers):
    total = 0
    for num in numbers:
        total += num
    return total / len(numbers)
```

Press `Ctrl+D` to submit.

### Example 2: Review Sample Files

```bash
# Review buggy code sample
cat samples/test_buggy.py | python main.py

# Review unoptimized code sample
cat samples/test_unoptimized.py | python main.py
```

## 📊 Output Example

```
🚀 Starting AI Code Review System
============================================================

🔍 Running rule-based checks...
   Found 2 rule-based issues
🐛 Running Bug Detection Agent...
   Found 3 potential bugs
⚡ Running Optimization Agent...
   Found 2 optimization opportunities
📋 Running Standards Checker Agent...
   Found 4 standards issues
🎯 Running Evaluation Agent (Building Consensus)...
   Consensus built: 11 total issues
   Quality Score: 45/100

============================================================
✅ Code Review Complete!
============================================================

┌─────────────────────────────────────────┐
│  📊 Code Review Report                  │
└─────────────────────────────────────────┘

🎯 Quality Score: 45/100

📈 Issues Summary:
   Total Issues: 11
   🔴 High: 3
   🟡 Medium: 5
   🟢 Low: 3

============================================================
📋 Detailed Findings:

1. 🔴 High - Line 7
   Issue: Division by zero if numbers list is empty
   Type: bug
   Confidence: High
   Detected by: BugDetector, RuleChecker

2. 🟡 Medium - Line 15
   Issue: Inefficient O(n²) algorithm, use set for lookups
   Type: optimization
   Confidence: Medium
   Detected by: Optimizer

...
```

## 🔧 Project Structure

```
agentic-code-review-langgraph/
├── agents/                 # AI Agents
│   ├── bug_detector.py    # Bug detection agent
│   ├── optimizer.py       # Code optimization agent
│   ├── standards_checker.py # Standards checking agent
│   └── evaluator.py       # Evaluation & consensus agent
├── graph/                 # LangGraph Workflow
│   ├── state.py          # State definition
│   └── workflow.py       # Workflow orchestration
├── prompts/              # Agent Prompts
│   └── agent_prompts.py  # System prompts for all agents
├── utils/                # Utilities
│   └── rule_checker.py   # Rule-based checks
├── samples/              # Test Files
│   ├── test_buggy.py    # Sample buggy code
│   └── test_unoptimized.py # Sample unoptimized code
├── main.py              # CLI entry point
├── requirements.txt     # Dependencies
├── .env.example        # Environment template
└── README.md           # This file
```

## 🎯 Key Features Explained

### 1. Rule-Based Checks

Fast, deterministic checks using Python's AST:
- Unused variables
- Long functions (>50 lines)
- Missing error handling
- Bad naming conventions
- Duplicate code blocks
- Missing docstrings

### 2. Multi-Agent Consensus

When multiple agents detect the same issue:
- **Confidence increases** from Medium → High
- **Severity upgrades** (Low → Medium → High)
- **Detected by** field shows which agents agreed

Example:
```
Issue: Division by zero
Detected by: BugDetector, RuleChecker
Confidence: High (2 agents agree!)
```

### 3. Quality Score Calculation

```
Score = 100
  - (High severity issues × 20)
  - (Medium severity issues × 10)
  - (Low severity issues × 5)
Minimum: 0
```

### 4. LangGraph Workflow

Sequential flow with state management:
```
Rule Check → Bug Detection → Optimization → Standards → Evaluation
```

Each node updates the shared state, and the Evaluator builds consensus at the end.

## 🔬 How Agents Communicate

### State Flow

```python
{
    'code': "...",
    'rule_issues': [...],        # From rule checker
    'bug_findings': [...],       # From bug detector
    'optimization_findings': [...], # From optimizer
    'standards_findings': [...], # From standards checker
    'final_report': {...},       # From evaluator
    'confidence_scores': {...},  # Consensus results
    'quality_score': 75          # Overall score
}
```

### Agent Interaction

1. **Rule Checker** runs first, adds findings to state
2. **Bug Detector** analyzes code, adds bug findings
3. **Optimizer** analyzes code, adds optimization findings
4. **Standards Checker** analyzes code, adds standards findings
5. **Evaluator** receives ALL findings, builds consensus:
   - Groups similar issues by line number and type
   - If multiple agents found same issue → increase confidence
   - Calculates final severity and quality score

## 📝 Customization

### Adding New Rules

Edit `utils/rule_checker.py`:

```python
def check_custom_rule(self, tree: ast.AST):
    """Add your custom rule check."""
    for node in ast.walk(tree):
        # Your logic here
        pass
```

### Modifying Agent Prompts

Edit `prompts/agent_prompts.py`:

```python
BUG_DETECTION_PROMPT = """
Your custom prompt here...
"""
```

### Adjusting Quality Score

Edit `agents/evaluator.py`:

```python
def _calculate_quality_score(self, severity_counts, total_issues):
    score = 100
    score -= severity_counts['High'] * 30  # Increase penalty
    # ...
```

## 🧪 Testing

### Run with Sample Files

```bash
# Test buggy code
python main.py < samples/test_buggy.py

# Test unoptimized code
python main.py < samples/test_unoptimized.py
```

### Expected Results

- **test_buggy.py**: Should find 5-7 bugs (division by zero, None references, etc.)
- **test_unoptimized.py**: Should find 3-4 optimization opportunities (O(n²), string concatenation, etc.)

## 🛠️ Troubleshooting

### Issue: "OPENAI_API_KEY not found"
**Solution**: Create `.env` file with your API key

### Issue: Import errors
**Solution**: Ensure you're in the project directory and virtual environment is activated

### Issue: "No module named 'langgraph'"
**Solution**: Run `pip install -r requirements.txt`

## 📚 Technologies Used

- **Python 3.9+**
- **LangGraph** - Workflow orchestration
- **LangChain** - LLM integration
- **OpenAI API** - GPT-4 for code analysis
- **Rich** - Beautiful terminal output
- **Python AST** - Code parsing

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Add more rule-based checks
- Support for more languages
- Web interface
- GitHub integration
- Custom report formats

## 📄 License

MIT License

## 🙏 Acknowledgments

- Built with LangGraph for stateful workflows
- Powered by OpenAI GPT-4
- Inspired by modern code review practices

---

**Made with ❤️ using LangGraph and OpenAI**