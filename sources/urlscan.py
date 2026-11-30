# sources/urlscan.py
import aiohttp
from sources.base import BaseSource
from core.config import Config

class UrlScanSource(BaseSource):
    """Fetches subdomains from the URLScan.io API."""

    async def fetch(self) -> set:
        subdomains = set()
        api_key = Config.URLSCAN_API_KEY
        
        # If the user didn't provide a key, silently exit
        if not api_key:
            return subdomains

        # Search for the exact domain
        url = f"https://urlscan.io/api/v1/search/?q=domain:{self.domain}"
        headers = {"API-Key": api_key}
        
        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    
                    # URLScan returns an array of scan results
                    results = data.get("results", [])
                    
                    for result in results:
                        # The domain is nested inside the 'task' object
                        task = result.get("task", {})
                        domain = task.get("domain", "").strip().lower()
                        
                        # Ensure it's a valid subdomain of our target
                        if domain.endswith(self.domain) and domain:
                            subdomains.add(domain)
                else:
                    pass
                    
        except Exception:
            pass
            
        return subdomains