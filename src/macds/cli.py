"""CLI module for MACDS."""

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(name="macds", help="Multi-Agent Collaborative Development System")
console = Console()


@app.command()
def version():
    """Show MACDS version."""
    from macds import __version__
    console.print(f"MACDS version: {__version__}")


@app.command()
def init(project_name: str = "my-project"):
    """Initialize a new MACDS project."""
    import os
    from pathlib import Path
    
    project_dir = Path(project_name)
    project_dir.mkdir(exist_ok=True)
    
    (project_dir / "docs").mkdir(exist_ok=True)
    (project_dir / "src").mkdir(exist_ok=True)
    (project_dir / "tests").mkdir(exist_ok=True)
    
    console.print(f"✅ Project '{project_name}' initialized!")


@app.command()
def agents():
    """List all available agents."""
    table = Table(title="Available Agents")
    table.add_column("ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Role", style="yellow")
    table.add_column("Status", style="magenta")
    
    agents_data = [
        ("pa-agent-001", "产品需求分析师", "PA-Agent", "idle"),
        ("arch-agent-002", "系统架构师", "ARCH-Agent", "idle"),
        ("fe-agent-003", "前端开发工程师", "FE-Agent", "idle"),
        ("be-agent-004", "后端开发工程师", "BE-Agent", "idle"),
        ("db-agent-005", "数据库专家", "DB-Agent", "idle"),
        ("qa-agent-006", "测试工程师", "QA-Agent", "idle"),
        ("devops-agent-007", "DevOps工程师", "DEVOPS-Agent", "idle"),
        ("cr-agent-008", "代码审查员", "CR-Agent", "idle"),
    ]
    
    for agent_id, name, role, status in agents_data:
        table.add_row(agent_id, name, role, status)
    
    console.print(table)


@app.command()
def run(
    description: str = typer.Argument(..., help="Project description or requirements"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Run in interactive mode"),
):
    """Run MACDS with a project description."""
    console.print(f"🚀 Starting MACDS with description: {description[:50]}...")
    console.print("📋 Initializing agents...")
    
    if interactive:
        console.print("🔧 Interactive mode enabled")
    
    console.print("✅ MACDS workflow started!")
    console.print("💡 Use 'macds status' to check progress")


@app.command()
def status():
    """Show current project status."""
    table = Table(title="Project Status")
    table.add_column("Phase", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Agent", style="yellow")
    
    phases = [
        ("Requirements Analysis", "⏳ Pending", "PA-Agent"),
        ("Architecture Design", "⏳ Pending", "ARCH-Agent"),
        ("Development", "⏳ Pending", "FE/BE/DB-Agent"),
        ("Testing", "⏳ Pending", "QA-Agent"),
        ("Deployment", "⏳ Pending", "DEVOPS-Agent"),
    ]
    
    for phase, status, agent in phases:
        table.add_row(phase, status, agent)
    
    console.print(table)


@app.command()
def config(
    show: bool = typer.Option(False, "--show", help="Show current configuration"),
    set_key: str = typer.Option(None, "--set", help="Set a configuration key"),
    value: str = typer.Option(None, "--value", help="Value to set"),
):
    """Manage MACDS configuration."""
    if show:
        console.print("📋 Current Configuration:")
        console.print("  LLM Provider: openai")
        console.print("  Model: gpt-4")
        console.print("  Redis URL: redis://localhost:6379")
        console.print("  Database: sqlite:///macds.db")
    elif set_key and value:
        console.print(f"✅ Set {set_key} = {value}")
    else:
        console.print("Use --show to display configuration")


if __name__ == "__main__":
    app()
