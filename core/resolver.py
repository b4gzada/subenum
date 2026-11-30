# core/resolver.py
import asyncio
import random
import string
import aiohttp
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from core.proxy_manager import ProxyManager

console = Console()

# Google DNS-over-HTTPS (DoH) Endpoint
DOH_URL = "https://dns.google/resolve"
DOH_HEADERS = {"Accept": "application/dns-json"}

async def check_wildcard(domain: str, session: aiohttp.ClientSession, proxy_manager: ProxyManager = None) -> set:
    """
    Checks if the domain has a wildcard DNS configuration using DoH.
    """
    random_sub = f"{''.join(random.choices(string.ascii_lowercase, k=8))}.{domain}"
    wildcard_ips = set()
    
    params = {"name": random_sub, "type": "A"}
    proxy_url = proxy_manager.get_next() if proxy_manager else None
    
    try:
        async with session.get(
            DOH_URL, 
            params=params, 
            headers=DOH_HEADERS, 
            timeout=aiohttp.ClientTimeout(total=5), 
            proxy=proxy_url
        ) as response:
            if response.status == 200:
                data = await response.json()
                # Status 0 means NOERROR (the DNS query succeeded)
                if data.get("Status") == 0 and "Answer" in data:
                    for answer in data["Answer"]:
                        # Type 1 is an IPv4 (A) record
                        if answer.get("type") == 1: 
                            wildcard_ips.add(answer["data"])
    except Exception:
        # If the wildcard check fails (e.g., proxy is dead), we just assume no wildcard 
        # rather than crashing the whole tool.
        pass
        
    return wildcard_ips

async def resolve_subdomains(domain: str, subdomains: set, quiet: bool = False, proxy_manager: ProxyManager = None) -> list[dict]:
    """
    Resolves a set of subdomains to their IP addresses using DNS-over-HTTPS (Google).
    Supports proxy rotation for maximum stealth.
    """
    valid_results = []
    
    # Semaphore to limit concurrent DoH requests
    semaphore = asyncio.Semaphore(100)
    
    timeout = aiohttp.ClientTimeout(total=5)
    # ssl=False prevents local certificate bundle issues from blocking DoH requests
    connector = aiohttp.TCPConnector(limit=100, ssl=False) 

    # Track if we've seen an error to avoid spamming the console
    error_logged = False

    async def resolve_single(sub: str, session: aiohttp.ClientSession, progress, task_id):
        nonlocal error_logged
        async with semaphore:
            params = {"name": sub, "type": "A"}
            
            # Get the next proxy in the rotation (returns None if no proxies are loaded)
            proxy_url = proxy_manager.get_next() if proxy_manager else None
            
            try:
                async with session.get(
                    DOH_URL, 
                    params=params, 
                    headers=DOH_HEADERS, 
                    timeout=timeout, 
                    proxy=proxy_url
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Status 0 = NOERROR (Found), Status 3 = NXDOMAIN (Dead)
                        if data.get("Status") == 0 and "Answer" in data:
                            ips = []
                            for answer in data["Answer"]:
                                if answer.get("type") == 1: # Type 1 is A record
                                    ips.append(answer["data"])
                            
                            if ips:
                                # Filter out wildcards
                                if not set(ips).intersection(wildcard_ips):
                                    valid_results.append({"subdomain": sub, "ip": ips[0]})
                    else:
                        # Handle HTTP errors from the DoH provider (e.g., 429 Too Many Requests)
                        if not error_logged and not quiet:
                            console.print(f"[red][!] DoH returned status {response.status}. Check network/VPN/Proxy.[/red]")
                            error_logged = True
                            
            except Exception as e:
                # Handle connection errors, timeouts, or dead proxies
                if not error_logged and not quiet:
                    console.print(f"[red][!] DoH Resolution Error: {e}[/red]")
                    error_logged = True
            finally:
                # ALWAYS update the progress bar, even if the request failed
                if progress is not None:
                    progress.update(task_id, advance=1)

    # Create the session for the DoH requests
    async with aiohttp.ClientSession(connector=connector) as session:
        
        if not quiet:
            console.print("[bold blue][*] Checking for wildcard DNS via DoH...[/bold blue]")
        
        # Pass the proxy_manager to the wildcard check
        wildcard_ips = await check_wildcard(domain, session, proxy_manager)
        
        if wildcard_ips and not quiet:
            console.print(f"[yellow][!] Wildcard detected! Filtering IPs: {', '.join(wildcard_ips)}[/yellow]")

        if not quiet:
            console.print(f"[bold blue][*] Resolving {len(subdomains)} subdomains via Google DoH...[/bold blue]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(bar_width=None),
                TaskProgressColumn(),
                console=console,
                transient=False
            ) as progress:
                task_id = progress.add_task("[cyan]Resolving DNS (DoH)...", total=len(subdomains))
                
                tasks = [resolve_single(sub, session, progress, task_id) for sub in subdomains]
                await asyncio.gather(*tasks)
        else:
            # Quiet mode: no progress bar
            tasks = [resolve_single(sub, session, None, None) for sub in subdomains]
            await asyncio.gather(*tasks)
            
    return valid_results