# sources/crtsh.py
import aiohttp
from sources.base import BaseSource

class CrtShSource(BaseSource):
    """Fetches subdomains from the crt.sh Certificate Transparency logs."""

    async def fetch(self) -> set:
        subdomains = set()
        
        # The URL for crt.sh API. 
        # %25 is the URL-encoded version of the '%' character. 
        # So it searches for '%.target.com' (meaning anything ending in .target.com)
        url = f"https://crt.sh/?q=%25.{self.domain}&output=json"
        
        try:
            # Use the shared session to make the request
            async with self.session.get(url) as response:
                # If the request was successful (HTTP 200)
                if response.status == 200:
                    # Parse the JSON response
                    data = await response.json(content_type=None)
                    
                    # Loop through every certificate entry
                    for entry in data:
                        # The 'name_value' contains the subdomain(s)
                        # Sometimes crt.sh returns multiple subdomains separated by newlines
                        name_value = entry.get('name_value', '')
                        
                        # Split by newline just in case
                        for line in name_value.split('\n'):
                            sub = line.strip().lower()
                            
                            # Basic cleanup: remove wildcards like '*.'
                            if sub.startswith('*.'):
                                sub = sub[2:]
                                
                            # Only add if it actually ends with our target domain
                            if sub.endswith(self.domain) and sub:
                                subdomains.add(sub)
                                
                else:
                    print(f"[!] crt.sh returned status code: {response.status}")
                    
        except Exception as e:
            print(f"[!] Error querying crt.sh: {e}")
            
        return subdomains