"""Main CLI for AI Code Review System."""

import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from graph.workflow import run_code_review

# Load environment variables
load_dotenv()

console = Console()


def display_results(final_state: dict):
    """Display review results in a beautiful format."""
    
    report = final_state['final_report']
    
    # Header
    console.print("\n")
    console.print(Panel.fit(
        "📊 [bold cyan]Code Review Report[/bold cyan]",
        border_style="cyan"
    ))
    
    # Quality Score
    quality_score = final_state['quality_score']
    score_color = "green" if quality_score >= 80 else "yellow" if quality_score >= 60 else "red"
    console.print(f"\n🎯 [bold]Quality Score:[/bold] [{score_color}]{quality_score}/100[/{score_color}]")
    
    # Severity Summary
    severity_counts = final_state['severity_counts']
    console.print(f"\n📈 [bold]Issues Summary:[/bold]")
    console.print(f"   Total Issues: {final_state['total_issues']}")
    console.print(f"   🔴 High: {severity_counts.get('High', 0)}")
    console.print(f"   🟡 Medium: {severity_counts.get('Medium', 0)}")
    console.print(f"   🟢 Low: {severity_counts.get('Low', 0)}")
    
    # Detailed Findings
    if 'findings' in report and report['findings']:
        console.print("\n" + "="*60)
        console.print("[bold]📋 Detailed Findings:[/bold]\n")
        
        for i, finding in enumerate(report['findings'], 1):
            severity = finding.get('severity', 'Low')
            severity_icon = "🔴" if severity == "High" else "🟡" if severity == "Medium" else "🟢"
            
            console.print(f"{i}. {severity_icon} [bold]{severity}[/bold] - Line {finding.get('line', 'N/A')}")
            console.print(f"   Issue: {finding.get('issue', 'No description')}")
            console.print(f"   Type: {finding.get('type', 'unknown')}")
            console.print(f"   Confidence: {finding.get('confidence', 'Medium')}")
            
            if 'detected_by' in finding:
                agents = ', '.join(finding['detected_by'])
                console.print(f"   Detected by: {agents}")
            
            console.print()
    
    # LLM Summary
    if 'summary' in report:
        console.print("\n" + "="*60)
        console.print("[bold]💡 AI Evaluation Summary:[/bold]\n")
        console.print(report['summary'])
    
    console.print("\n" + "="*60 + "\n")


def main():
    """Main CLI function."""
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        console.print("[bold red]❌ Error: OPENAI_API_KEY not found in environment![/bold red]")
        console.print("Please create a .env file with your OpenAI API key.")
        return
    
    console.print("\n[bold cyan]🤖 AI Code Review System[/bold cyan]")
    console.print("[dim]Powered by LangGraph & OpenAI[/dim]\n")
    
    # Get code input
    console.print("[bold]Enter your Python code (press Ctrl+D or Ctrl+Z when done):[/bold]\n")
    
    try:
        lines = []
        while True:
            try:
                line = input()
                lines.append(line)
            except EOFError:
                break
        
        code = '\n'.join(lines)
        
        if not code.strip():
            console.print("[yellow]⚠️  No code provided![/yellow]")
            return
        
        # Run review
        final_state = run_code_review(code)
        
        # Display results
        display_results(final_state)
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Review cancelled by user.[/yellow]")
    except Exception as e:
        console.print(f"\n[bold red]❌ Error: {str(e)}[/bold red]")


if __name__ == "__main__":
    main()

# Made with Bob
