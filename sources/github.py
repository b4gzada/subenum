# sources/github.py
import aiohttp
import re
from sources.base import BaseSource
from core.config import Config

class GitHubSource(BaseSource):
    """Fetches subdomains from GitHub Code Search."""

    async def fetch(self) -> set:
        subdomains = set()
        api_key = Config.GITHUB_TOKEN
        
        if not api_key:
            return subdomains

        # Search for the exact domain in public code
        url = f"https://api.github.com/search/code?q=\"{self.domain}\"&per_page=100"
        
        headers = {
            "Authorization": f"token {api_key}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json(content_type=None)
                    items = data.get("items", [])
                    
                    # Regex to find any subdomain ending with our target domain
                    # Example: matches "api.target.com" or "dev-staging.target.com"
                    pattern = re.compile(rf'([a-zA-Z0-9.-]+\.{re.escape(self.domain)})')
                    
                    for item in items:
                        # Combine repo name and file path into one string to search
                        repo_name = item.get("repository", {}).get("full_name", "")
                        file_path = item.get("path", "")
                        html_url = item.get("html_url", "")
                        
                        text_to_check = f"{repo_name} {file_path} {html_url}"
                        
                        # Find all matches in this text
                        matches = pattern.findall(text_to_check)
                        for match in matches:
                            sub = match.strip().lower()
                            if sub.endswith(self.domain) and sub:
                                subdomains.add(sub)
                                
                elif response.status == 403:
                    # 403 means rate limit exceeded (GitHub allows 30 search req/min for authenticated users)
                    pass
                else:
                    pass
                    
        except Exception:
            pass
            
        return subdomains