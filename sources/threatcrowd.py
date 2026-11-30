
# sources/threatcrowd.py
import aiohttp
from sources.base import BaseSource

class ThreatCrowdSource(BaseSource):
    """Fetches subdomains from the ThreatCrowd API."""

    async def fetch(self) -> set:
        subdomains = set()
        
        url = f"https://www.threatcrowd.org/searchApi/v2/domain/report/?domain={self.domain}"
        
        # ThreatCrowd can be slow, so we set a strict 15-second timeout for this specific request
        timeout = aiohttp.ClientTimeout(total=15)
        
        try:
            async with self.session.get(url, timeout=timeout) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    
                    # ThreatCrowd returns a "responseCode" of "1" if successful
                    if data.get("responseCode") == "1":
                        # The subdomains are in a list under the 'subdomains' key
                        raw_subs = data.get("subdomains", [])
                        
                        for sub in raw_subs:
                            sub = sub.strip().lower()
                            if sub.endswith(self.domain) and sub:
                                subdomains.add(sub)
                else:
                    pass
                    
        except Exception:
            # ThreatCrowd is known to occasionally timeout or drop connections.
            # We silently catch errors so it doesn't slow down the rest of the tool.
            pass
            
        return subdomains