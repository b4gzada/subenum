# core/engine.py
import asyncio
import aiohttp
from pathlib import Path
from typing import Set, List
from rich.console import Console

# Import all passive sources
from sources.crtsh import CrtShSource
from sources.wayback import WaybackSource
from sources.anubis import AnubisSource
from sources.hackertarget import HackerTargetSource
from sources.threatcrowd import ThreatCrowdSource
from sources.bufferover import BufferOverSource
from sources.virustotal import VirusTotalSource
from sources.alienvault import AlienVaultSource
from sources.urlscan import UrlScanSource
from sources.github import GitHubSource

# Import core utilities
from core.resolver import resolve_subdomains
from core.prober import probe_subdomains
from core.config import Config
from core.permutator import generate_permutations
from core.proxy_manager import ProxyManager # <--- Added ProxyManager

console = Console()

def load_wordlist(wordlist_path: Path, domain: str) -> Set[str]:
    """Reads a wordlist file line-by-line and generates subdomains."""
    subdomains = set()
    try:
        with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                word = line.strip().lower()
                if word and word.replace('-', '').replace('_', '').isalnum(): 
                    subdomains.add(f"{word}.{domain}")
    except Exception as e:
        console.print(f"[red][!] Error reading wordlist: {e}[/red]")
    return subdomains

async def run_engine(
    domain: str, 
    wordlist: Path = None, 
    run_passive: bool = True, 
    permute: bool = False, 
    quiet: bool = False,
    proxy_manager: ProxyManager = None  # <--- Added proxy_manager
) -> List[dict]:
    
    passive_subdomains: Set[str] = set()
    brute_subdomains: Set[str] = set()

    # ==========================================
    # PHASE 3: PASSIVE ENUMERATION (NO PROXY)
    # ==========================================
    if run_passive:
        timeout = aiohttp.ClientTimeout(total=30)
        connector = aiohttp.TCPConnector(limit=100, ssl=False)

        if not quiet:
            console.print("[bold blue][*] Initializing shared HTTP session...[/bold blue]")

        # We DO NOT pass the proxy here. OSINT APIs don't need it.
        async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
            sources = [
                CrtShSource(domain, session), WaybackSource(domain, session),
                AnubisSource(domain, session), HackerTargetSource(domain, session),
                ThreatCrowdSource(domain, session), BufferOverSource(domain, session)
            ] 
            
            if Config.VIRUSTOTAL_API_KEY: sources.append(VirusTotalSource(domain, session))
            if Config.ALIENVAULT_API_KEY: sources.append(AlienVaultSource(domain, session))
            if Config.URLSCAN_API_KEY: sources.append(UrlScanSource(domain, session))
            if Config.GITHUB_TOKEN: sources.append(GitHubSource(domain, session))

            if not quiet:
                console.print(f"[bold blue][*] Launching {len(sources)} concurrent passive tasks...[/bold blue]")

            tasks = [source.fetch() for source in sources]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, Exception):
                    if not quiet:
                        console.print(f"[red][!] A source failed: {result}[/red]")
                elif isinstance(result, set):
                    passive_subdomains.update(result)
    else:
        if not quiet:
            console.print("[bold yellow][*] Passive mode disabled. Skipping OSINT sources.[/bold yellow]")

    # ==========================================
    # PHASE 5: ACTIVE BRUTE-FORCING
    # ==========================================
    if wordlist:
        if not quiet:
            console.print(f"[bold blue][*] Loading wordlist from {wordlist.name}...[/bold blue]")
        brute_subdomains = load_wordlist(wordlist, domain)
        if not quiet:
            console.print(f"[bold green][+] Generated {len(brute_subdomains)} brute-force targets.[/bold green]")
    else:
        if not quiet:
            console.print("[bold yellow][*] Active mode disabled. Skipping brute-force.[/bold yellow]")

    # ==========================================
    # MERGE RESULTS
    # ==========================================
    all_subdomains = passive_subdomains.union(brute_subdomains)

    # ==========================================
    # PHASE 5.5: DNS PERMUTATIONS
    # ==========================================
    if permute and all_subdomains:
        if not quiet:
            console.print(f"[bold blue][*] Generating advanced permutations for {len(all_subdomains)} base subdomains...[/bold blue]")
        permuted_subs = generate_permutations(all_subdomains, domain)
        all_subdomains.update(permuted_subs)
        if not quiet:
            console.print(f"[bold green][+] Generated {len(permuted_subs)} unique permutations. Total to resolve: {len(all_subdomains)}[/bold green]")

    # ==========================================
    # PHASE 4: DNS RESOLUTION (WITH PROXY)
    # ==========================================
    if all_subdomains:
        if not quiet:
            console.print(f"[bold blue][*] Resolving and filtering {len(all_subdomains)} unique subdomains...[/bold blue]")
            
        # Pass the proxy_manager to the DoH resolver!
        dns_validated = await resolve_subdomains(domain, all_subdomains, quiet, proxy_manager)
        
        # ==========================================
        # PHASE 6: HTTP PROBING (WITH PROXY)
        # ==========================================
        if dns_validated:
            # Pass the proxy_manager to the HTTP prober!
            final_results = await probe_subdomains(dns_validated, quiet, proxy_manager)
            return final_results
        else:
            return []
    else:
        return []