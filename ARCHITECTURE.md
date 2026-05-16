# Agentic Code Review System - Architecture

## System Overview

This is a multi-agent code review system built with LangGraph that provides comprehensive code analysis through specialized agents working in a coordinated workflow.

## Architecture Diagram

```mermaid
graph TD
    A[Code Input] --> B[Rule-Based Pre-Validation]
    B --> C{Valid Code?}
    C -->|No| D[Return Validation Errors]
    C -->|Yes| E[LangGraph Workflow Start]
    
    E --> F[Bug Detection Agent]
    E --> G[Code Optimization Agent]
    E --> H[Security Analysis Agent]
    E --> I[Code Standards Agent]
    
    F --> J[Evaluation Agent]
    G --> J
    H --> J
    I --> J
    
    J --> K{Consensus Reached?}
    K -->|No| L[Request Re-Analysis]
    L --> F
    K -->|Yes| M[Generate Final Report]
    M --> N[Output Results]
```

## Agent Responsibilities

### 1. Bug Detection Agent
- Identifies logical errors and potential runtime issues
- Detects null pointer exceptions, type mismatches
- Finds infinite loops and resource leaks
- Checks error handling completeness

### 2. Code Optimization Agent
- Analyzes algorithmic complexity
- Identifies performance bottlenecks
- Suggests better data structures
- Recommends code refactoring opportunities

### 3. Security Analysis Agent
- Detects SQL injection vulnerabilities
- Identifies XSS and CSRF risks
- Checks for hardcoded credentials
- Validates input sanitization

### 4. Code Standards Agent
- Enforces naming conventions
- Checks code formatting and style
- Validates documentation completeness
- Ensures best practices adherence

### 5. Evaluation Agent
- Aggregates findings from all agents
- Resolves conflicting recommendations
- Prioritizes issues by severity
- Generates consensus-based final report

## State Management

```mermaid
stateDiagram-v2
    [*] --> PreValidation
    PreValidation --> AgentAnalysis: Valid
    PreValidation --> [*]: Invalid
    
    AgentAnalysis --> BugDetection
    AgentAnalysis --> Optimization
    AgentAnalysis --> Security
    AgentAnalysis --> Standards
    
    BugDetection --> Evaluation
    Optimization --> Evaluation
    Security --> Evaluation
    Standards --> Evaluation
    
    Evaluation --> Consensus: Agreement
    Evaluation --> AgentAnalysis: Disagreement
    Consensus --> [*]
```

## Workflow States

1. **PreValidation**: Rule-based syntax and structure checks
2. **AgentAnalysis**: Parallel execution of specialized agents
3. **Evaluation**: Multi-agent consensus building
4. **Consensus**: Final report generation

## Technology Stack

- **LangGraph**: Workflow orchestration and state management
- **OpenAI API**: LLM-powered code analysis
- **Python**: Core implementation language
- **AST Parsing**: Static code analysis for Python/JavaScript

## Key Features

1. **Stateful Workflow**: Maintains context across agent interactions
2. **Multi-Agent Consensus**: Reduces false positives through collaboration
3. **Rule-Based Pre-Checks**: Fast validation before LLM analysis
4. **Extensible Design**: Easy to add new agents or languages
5. **Detailed Reporting**: Structured output with severity levels

## Data Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Orchestrator
    participant Agents
    participant Evaluator
    
    User->>CLI: Submit Code
    CLI->>Orchestrator: Initialize Review
    Orchestrator->>Orchestrator: Pre-Validation
    Orchestrator->>Agents: Distribute Analysis Tasks
    
    par Parallel Analysis
        Agents->>Agents: Bug Detection
        Agents->>Agents: Optimization
        Agents->>Agents: Security
        Agents->>Agents: Standards
    end
    
    Agents->>Evaluator: Submit Findings
    Evaluator->>Evaluator: Build Consensus
    Evaluator->>Orchestrator: Final Report
    Orchestrator->>CLI: Format Results
    CLI->>User: Display Report
```

## Configuration

The system supports configuration through:
- Environment variables for API keys
- YAML config for agent parameters
- CLI flags for runtime options

## Extensibility Points

1. **New Agents**: Add specialized agents for specific domains
2. **Language Support**: Extend parsers for additional languages
3. **Custom Rules**: Define project-specific validation rules
4. **Output Formats**: Support JSON, HTML, Markdown reports