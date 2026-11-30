# core/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# 1. Define the XDG config path (Linux standard)
XDG_CONFIG_DIR = Path.home() / ".config" / "subenum"
XDG_ENV_FILE = XDG_CONFIG_DIR / ".env"

# 2. Load .env from the XDG config directory (for installed usage)
if XDG_ENV_FILE.exists():
    load_dotenv(XDG_ENV_FILE)

# 3. Also load .env from the current working directory (for development)
# This allows developers to override keys locally without editing the global config
load_dotenv()

class Config:
    # Tier 2 API Keys
    VIRUSTOTAL_API_KEY: str = os.getenv("VIRUSTOTAL_API_KEY", "")
    ALIENVAULT_API_KEY: str = os.getenv("ALIENVAULT_API_KEY", "")
    URLSCAN_API_KEY: str = os.getenv("URLSCAN_API_KEY", "")
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")

    @classmethod
    def get_active_sources(cls) -> list[str]:
        active = []
        if cls.VIRUSTOTAL_API_KEY: active.append("virustotal")
        if cls.ALIENVAULT_API_KEY: active.append("alienvault")
        if cls.URLSCAN_API_KEY: active.append("urlscan")
        if cls.GITHUB_TOKEN: active.append("github")
        return active