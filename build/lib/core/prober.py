# core/prober.py
import asyncio
import random
import re
import aiohttp
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from core.proxy_manager import ProxyManager  # <--- Added ProxyManager import

console = Console()

# Fast regex to extract the <title> tag, ignoring case and attributes
TITLE_REGEX = re.compile(r'<title[^>]*>([^<]+)</title>', re.IGNORECASE)

# Realistic, modern browser User-Agents for stealth
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0"
]

def get_browser_headers() -> dict:
    """
    Generates a randomized, realistic set of HTTP headers to mimic a real browser.
    """
    ua = random.choice(USER_AGENTS)
    return {
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0"
    }

async def probe_subdomains(resolved_subs: list[dict], quiet: bool = False, proxy_manager: ProxyManager = None) -> list[dict]:
    """
    Probes resolved subdomains via HTTP/HTTPS to get status, length, redirect, and title.
    Includes stealth browser headers and proxy rotation for maximum stealth.
    """
    probed_results = []
    semaphore = asyncio.Semaphore(200) # High concurrency for fast probing
    
    timeout = aiohttp.ClientTimeout(total=15)
    # ssl=False prevents errors from self-signed, expired, or mismatched certs during recon
    connector = aiohttp.TCPConnector(limit=200, ssl=False)

    async def probe_single(item, session, progress, task_id):
        sub = item['subdomain']
        ip = item['ip']
        
        # Generate fresh browser headers for this specific request
        headers = get_browser_headers()
        
        # Get the next proxy in the rotation (returns None if no proxies are loaded)
        proxy_url = proxy_manager.get_next() if proxy_manager else None
        
        async with semaphore:
            result = None
            
            # 1. Try HTTPS first
            url = f"https://{sub}"
            try:
                # Inject proxy=proxy_url here
                async with session.get(url, headers=headers, timeout=timeout, allow_redirects=True, proxy=proxy_url) as resp:
                    result = await process_response(sub, ip, url, resp)
            except Exception:
                # 2. Fallback to HTTP if HTTPS fails (connection refused, SSL error, proxy timeout, etc.)
                url = f"http://{sub}"
                try:
                    # Inject proxy=proxy_url here as well
                    async with session.get(url, headers=headers, timeout=timeout, allow_redirects=True, proxy=proxy_url) as resp:
                        result = await process_response(sub, ip, url, resp)
                except Exception:
                    # 3. Completely offline, blocked by WAF, or proxy failed
                    result = {"subdomain": sub, "ip": ip, "status": 0, "length": 0, "redirect": "-", "title": "Offline"}
            
            probed_results.append(result)
            
            # LIVE FEED: Print only if it's not "Offline" (status > 0)
            if result['status'] > 0 and not quiet:
                title_clean = result['title'].replace('\n', '').replace('\r', '').strip()[:40] # Truncate long titles
                console.print(f"[bold green]✔[/bold green] {sub:<35} | [cyan]{result['status']:<3}[/cyan] | [yellow]{result['length']:>6}B[/yellow] | [dim]{title_clean}[/dim]")
                
            if progress is not None:
                progress.update(task_id, advance=1)

    async def process_response(sub, ip, requested_url, resp):
        # Determine redirect location
        final_url = str(resp.url)
        redirect = final_url if final_url != requested_url else "-"
        
        # Get content length from headers (aiohttp property)
        length = resp.content_length
        
        # We MUST await resp.text() to read the body for title extraction
        # errors='ignore' prevents crashes on weird or non-UTF8 encodings
        text = await resp.text(errors='ignore')
        
        # Fallback to actual text length if header is missing
        if length is None:
            length = len(text)
            
        # Extract title using regex
        title_match = TITLE_REGEX.search(text)
        title = title_match.group(1).strip() if title_match else "No Title"
        
        return {
            "subdomain": sub,
            "ip": ip,
            "status": resp.status,
            "length": int(length),
            "redirect": redirect,
            "title": title
        }

    if not quiet:
        stealth_status = " (Stealth + Proxy Mode)" if proxy_manager and proxy_manager.has_proxies() else " (Stealth Mode)"
        console.print(f"[bold blue][*] HTTP Probing {len(resolved_subs)} valid subdomains{stealth_status}...[/bold blue]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=None),
            TaskProgressColumn(),
            console=console,
            transient=False
        ) as progress:
            task_id = progress.add_task("[cyan]Probing HTTP...", total=len(resolved_subs))
            
            async with aiohttp.ClientSession(connector=connector) as session:
                tasks = [probe_single(item, session, progress, task_id) for item in resolved_subs]
                await asyncio.gather(*tasks)
    else:
        # Quiet mode: no progress bar, no live prints
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [probe_single(item, session, None, None) for item in resolved_subs]
            await asyncio.gather(*tasks)

    # Sort by subdomain for clean, predictable output
    return sorted(probed_results, key=lambda x: x['subdomain'])