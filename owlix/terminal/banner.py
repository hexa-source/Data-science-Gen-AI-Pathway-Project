
from rich.console import Console
from rich.panel import Panel
from rich import box

console = Console()

def display_banner():
    banner = """Welcome to OwlixShell v0.1.0
    
        ABOUT:
            OwlixShell is a Python-powered command-line environment designed for scientific computing,
            data science, statistical analysis, machine learning, and deep learning.
            
        AIM:
            OwlixShell aims to provide an integrated environment for data manipulation, computational research,
            statistical research, model development, experimentation, and intelligent computing.
        
            OwlixShell is built around modularity, flexibility, and extensibility.
            
        VERSION:
            version: 0.1.0
        """
    console.print(Panel(banner, title="OWLIX SHELL", subtitle="Computational Environment",
                        border_style="cyan", style="green", box=box.HEAVY))
    console.print("Type 'help' to see available commands. Type 'exit' to quit.", style="green")