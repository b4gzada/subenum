# sources/anubis.py
import aiohttp
from sources.base import BaseSource

class AnubisSource(BaseSource):
    """Fetches subdomains from the Anubis DB API."""

    async def fetch(self) -> set:
        subdomains = set()
        
        # The Anubis DB API endpoint
        url = f"https://jonlu.ca/anubis/subdomains/{self.domain}"
        
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    # Anubis returns a simple JSON array of strings: ["sub1.com", "sub2.com"]
                    data = await response.json(content_type=None)
                    
                    if isinstance(data, list):
                        for sub in data:
                            sub = sub.strip().lower()
                            # Basic validation: ensure it ends with our target domain
                            if sub.endswith(self.domain) and sub:
                                subdomains.add(sub)
                else:
                    # Anubis sometimes returns 404 if no subdomains are found. That's fine.
                    pass
                    
        except Exception as e:
            # We silently catch errors so one failing source doesn't crash the tool
            pass
            
        return subdomains