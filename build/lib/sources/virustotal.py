# sources/virustotal.py
import aiohttp
from sources.base import BaseSource
from core.config import Config

class VirusTotalSource(BaseSource):
    """Fetches subdomains from the VirusTotal API."""

    async def fetch(self) -> set:
        subdomains = set()
        api_key = Config.VIRUSTOTAL_API_KEY
        
        # If the user didn't provide a key in the .env file, silently exit
        if not api_key:
            return subdomains

        url = f"https://www.virustotal.com/api/v3/domains/{self.domain}/subdomains"
        headers = {"x-apikey": api_key}
        
        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    
                    # VirusTotal returns the subdomains in the 'data' array
                    for entry in data.get("data", []):
                        # The subdomain is under the 'id' key
                        sub = entry.get("id", "").strip().lower()
                        if sub.endswith(self.domain) and sub:
                            subdomains.add(sub)
                            
                elif response.status == 429:
                    # 429 means Too Many Requests (Rate limit hit)
                    pass
                else:
                    pass
                    
        except Exception:
            pass
            
        return subdomains