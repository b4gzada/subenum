import aiohttp
from abc import ABC, abstractmethod

class BaseSource(ABC):
    """Abstract base class for all subdomain enumeration sources."""
    
    def __init__(self, domain: str, session: aiohttp.ClientSession):
        self.domain = domain
        self.session = session
        self.name = self.__class__.__name__

    @abstractmethod
    async def fetch(self) -> set:
        """
        Fetch subdomains from the source.
        Must return a set of unique, lowercase subdomain strings.
        """
        pass