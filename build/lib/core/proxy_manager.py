# core/proxy_manager.py
import itertools
from pathlib import Path
from rich.console import Console

console = Console()

class ProxyManager:
    """
    Manages a pool of proxies and provides infinite rotation.
    """
    def __init__(self, proxies: list[str] = None):
        self.proxies = proxies or []
        # itertools.cycle allows us to loop through the list infinitely
        self._cycle = itertools.cycle(self.proxies) if self.proxies else None

    @classmethod
    def from_cli(cls, single_proxy: str = None, proxy_file: Path = None):
        """
        Factory method to create a ProxyManager from CLI arguments.
        """
        proxies = []
        
        if single_proxy:
            proxies.append(cls._format_proxy(single_proxy))
            
        if proxy_file and proxy_file.exists():
            try:
                with open(proxy_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        # Ignore empty lines and comments
                        if line and not line.startswith('#'):
                            proxies.append(cls._format_proxy(line))
                if proxies:
                    console.print(f"[green][+] Loaded {len(proxies)} proxies from {proxy_file.name}[/green]")
            except Exception as e:
                console.print(f"[red][!] Error reading proxy file: {e}[/red]")
                
        return cls(proxies)

    @staticmethod
    def _format_proxy(proxy_str: str) -> str:
        """
        Ensures the proxy string has a scheme (aiohttp requires http:// or socks5://).
        """
        if "://" not in proxy_str:
            return f"http://{proxy_str}"
        return proxy_str

    def get_next(self) -> str | None:
        """
        Returns the next proxy in the rotation. Returns None if no proxies are loaded.
        """
        if not self._cycle:
            return None
        return next(self._cycle)
        
    def has_proxies(self) -> bool:
        return bool(self.proxies)