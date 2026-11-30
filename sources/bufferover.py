# sources/bufferover.py
import aiohttp
from sources.base import BaseSource

class BufferOverSource(BaseSource):
    """Fetches subdomains from the BufferOver.run free DNS API."""

    async def fetch(self) -> set:
        subdomains = set()
        
        # The classic free DNS endpoint for BufferOver
        url = f"https://dns.bufferover.run/dns?q=.{self.domain}"
        
        try:
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    
                    # BufferOver returns data in FDNS_A (IPv4) and FDNS_CNAME lists
                    for key in ["FDNS_A", "FDNS_CNAME"]:
                        records = data.get(key, [])
                        
                        for record in records:
                            # The format is usually "1.2.3.4,subdomain.target.com"
                            parts = record.split(',')
                            
                            if len(parts) >= 2:
                                sub = parts[1].strip().lower()
                            else:
                                # Fallback just in case the format is weird
                                sub = parts[0].strip().lower()
                                
                            if sub.endswith(self.domain) and sub:
                                subdomains.add(sub)
                else:
                    pass
                    
        except Exception:
            # Silently catch errors
            pass
            
        return subdomains