# sources/hackertarget.py
import aiohttp
from sources.base import BaseSource

class HackerTargetSource(BaseSource):
    """Fetches subdomains from the HackerTarget Host Search API."""

    async def fetch(self) -> set:
        subdomains = set()
        
        url = f"https://api.hackertarget.com/hostsearch/?q={self.domain}"
        
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    # HackerTarget returns plain text, not JSON
                    text_data = await response.text()
                    
                    # HackerTarget returns plain text errors if something goes wrong
                    if "error" in text_data.lower() or "no records" in text_data.lower():
                        return subdomains

                    # Parse line by line
                    for line in text_data.splitlines():
                        line = line.strip()
                        if not line:
                            continue
                            
                        # Split by comma to separate the subdomain from the IP
                        # Example line: "www.beenar.net,192.124.249.35"
                        parts = line.split(',')
                        if len(parts) >= 1:
                            sub = parts[0].strip().lower()
                            
                            # Basic validation
                            if sub.endswith(self.domain) and sub:
                                subdomains.add(sub)
                else:
                    pass
                    
        except Exception as e:
            # Silently catch errors
            pass
            
        return subdomains