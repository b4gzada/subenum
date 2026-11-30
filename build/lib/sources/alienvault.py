# sources/alienvault.py
import aiohttp
from sources.base import BaseSource
from core.config import Config

class AlienVaultSource(BaseSource):
    """Fetches subdomains from the AlienVault OTX Passive DNS API."""

    async def fetch(self) -> set:
        subdomains = set()
        api_key = Config.ALIENVAULT_API_KEY
        
        # If the user didn't provide a key, silently exit
        if not api_key:
            return subdomains

        url = f"https://otx.alienvault.com/api/v1/indicators/domain/{self.domain}/passive_dns"
        headers = {"X-OTX-API-KEY": api_key}
        
        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    
                    # The subdomains are in the 'passive_dns' list
                    passive_dns = data.get("passive_dns", [])
                    
                    for record in passive_dns:
                        # The subdomain is stored under the 'hostname' key
                        sub = record.get("hostname", "").strip().lower()
                        if sub.endswith(self.domain) and sub:
                            subdomains.add(sub)
                else:
                    pass
                    
        except Exception:
            pass
            
        return subdomains