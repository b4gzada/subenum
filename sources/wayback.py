# sources/wayback.py
import aiohttp
from urllib.parse import urlparse
from sources.base import BaseSource

class WaybackSource(BaseSource):
    """Fetches subdomains from the Wayback Machine CDX API."""

    async def fetch(self) -> set:
        subdomains = set()
        
        # The CDX API URL. 
        # fl=original: Only return the URL column (saves massive bandwidth).
        # collapse=urlkey: Groups duplicate URLs together (crucial for speed).
        url = f"http://web.archive.org/cdx/search/cdx?url=*.{self.domain}/*&output=json&fl=original&collapse=urlkey"
        
        try:
            # Wayback machine can be slow, so we give it a 60 second timeout
            async with self.session.get(url, timeout=60) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    
                    # The very first row in the JSON is just the header ["original"].
                    # We skip it by starting the loop at index 1.
                    for row in data[1:]:
                        original_url = row[0]
                        
                        # We need to extract just the domain from the full URL 
                        # (e.g., turn "https://dev.target.com/api" into "dev.target.com")
                        parsed = urlparse(original_url)
                        hostname = parsed.hostname
                        
                        # Ensure it's a valid hostname and ends with our target domain
                        if hostname and hostname.endswith(self.domain):
                            subdomains.add(hostname.lower())
                            
                else:
                    print(f"[!] Wayback Machine returned status code: {response.status}")
                    
        except Exception as e:
            print(f"[!] Error querying Wayback Machine: {e}")
            
        return subdomains