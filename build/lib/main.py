#!/usr/bin/env python3
import typer
import asyncio
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from core.config import Config
from core.engine import run_engine
from utils.output import save_results
from core.proxy_manager import ProxyManager


app = typer.Typer(help="subdomain enum tool", add_completion=False)
console = Console()

@app.command()
def main(
    domain: str = typer.Option(..., "-d", "--domain", help="Target domain to enumerate (target.com)"),
    wordlist: Path = typer.Option(None, "-w", "--wordlist", help="Path to wordlist for active brute-forcing", exists=True),
    passive: bool = typer.Option(False, "-p", "--passive", help="Run passive OSINT enumeration"),
    output: Path = typer.Option(None, "-o", "--output", help="Output file path (.txt, .csv, .json)"),
    quiet: bool = typer.Option(False, "-q", "--quiet", help="Quiet mode"),
    permute: bool = typer.Option(False, "--permute", help="Enable DNS permutations on found subdomains"),
    proxy: str = typer.Option(None, "--proxy", help="Single proxy URL (e.g., http://user:pass@ip:port)"),
    proxy_file: Path = typer.Option(None, "--proxy-file", help="Path to a text file containing a list of proxies", exists=True),
):
    """
    Subenum: Passive-first subdomain enum
    """

    # 1. clean input
    domain = domain.lower().strip()
    if domain.startswith("https://"): domain = domain[8:]
    elif domain.startswith("http://"): domain = domain[7:]
    domain = domain.split('/')[0].rstrip('/')
    
    # 2. Determine execution modes
    run_passive = passive
    run_active = wordlist is not None
    
    # Default to passive if the user didn't specify either mode
    if not run_passive and not run_active:
        run_passive = True 

    # 3. check for optional api keys
    active_tier2 = Config.get_active_sources()

    # Initialize Proxy Manager
    proxy_manager = ProxyManager.from_cli(proxy, proxy_file)
    

    # 4. print banner and config (not in quiet mode)
    if not quiet:
        # Determine mode string for the banner
        if run_passive and run_active:
            mode_str = "Passive + Active"
        elif run_passive:
            mode_str = "Passive Only"
        else:
            mode_str = "Active Only"

        banner = f"[bold green]Target:[/bold green] {domain}\n"
        banner += f"[bold green]Mode:[/bold green] {mode_str}\n"
        if active_tier2:
            banner += f"[bold green]Tier 2 (With API) Sources:[/bold green] {', '.join(active_tier2)}"
        else:
            banner += "[bold yellow]Tier 2 Sources:[/bold yellow] None (using Tier 1 only)"
        
        console.print(Panel(banner, title="[bold cyan]Subenum[/bold cyan]", border_style="blue"))

    # 5. Call the Async Orchestrator
    if not quiet:
        console.print("\n[bold yellow]Starting Async Engine...[/bold yellow]")
    
    # Pass the mode flags to the engine
    results = asyncio.run(run_engine(domain, wordlist, run_passive, permute, quiet, proxy_manager))


    # 6. Handle output formatting
    if not quiet:
        # Count only "alive" subdomains (status > 0)
        alive_count = sum(1 for r in results if r['status'] > 0)
        console.print(f"\n[bold green][+] Found {alive_count} alive subdomains out of {len(results)} resolved.[/bold green]")
        
        if results:
            from rich.table import Table
            table = Table(title="HTTP Probe Results", show_header=True, header_style="bold magenta")
            table.add_column("Subdomain", style="cyan", no_wrap=True)
            table.add_column("IP", style="blue", no_wrap=True)
            table.add_column("Status", style="green", justify="center")
            table.add_column("Length", style="yellow", justify="right")
            table.add_column("Title", style="white")
            
            for r in results:
                if r['status'] > 0: # Only show alive subdomains in the main table
                    # Clean up title for terminal display
                    clean_title = r['title'].replace('\n', '').replace('\r', '').strip()[:50]
                    table.add_row(
                        r['subdomain'],
                        r['ip'],
                        str(r['status']),
                        str(r['length']),
                        clean_title
                    )
                    
            console.print(table)

    if output:
        save_results(results, output)

    if not quiet:
        console.print("\n[bold green]Execution Complete.[/bold green]")

if __name__ == "__main__":
    app()