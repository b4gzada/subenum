Subenum
Subenum is an advanced, asynchronous, and stealth-first subdomain enumeration tool designed for bug bounty hunters, penetration testers, and security researchers.
Unlike traditional tools that rely on a single method, Subenum combines Passive OSINT, Active Brute-Forcing, Intelligent DNS Permutations, and Stealth HTTP Probing into a single, highly optimized pipeline.


Key Features
--Passive OSINT (10 Sources): Aggregates data from crt.sh, Wayback Machine, Anubis DB, HackerTarget,        ThreatCrowd, BufferOver, VirusTotal, AlienVault OTX, URLScan, and GitHub.

--Active Brute-Forcing: Rapidly tests custom wordlists against the target domain.

--Intelligent Permutations: Automatically generates advanced, enterprise-grade subdomain variations (e.g., api-dev-01, staging-portal) based on subdomains already discovered.


--Built-in OpSec & Stealth:
    +DNS-over-HTTPS (DoH): Routes all DNS queries through Google's encrypted DoH API, hiding your resolver from the target.

    +Browser Mimicry: Randomizes legitimate User-Agents and injects standard browser headers to bypass basic WAF bot-detection.

    +Proxy Rotation: Supports single or rotating proxy lists to completely mask your source IP during active probing.

--Blazing Fast: Fully asynchronous architecture (asyncio + aiohttp) with smart concurrency limits and wildcard DNS filtering.


Installation
1. Clone the repository:

   git clone https://github.com/yourusername/subenum.git
   cd subenum


2. Create and activate a virtual environment (Recommended):

   python3 -m venv myenv
   source myenv/bin/activate  # On Windows: myenv\Scripts\activate


3. Install dependencies:

   pip install -r requirements.txt


Configuration (Optional but Recommended)

To unlock high-yield Tier 2 OSINT sources, create a .env file in the root directory and add your free API keys:

# Tier 2 API Keys (Leave blank if not using)
VIRUSTOTAL_API_KEY=your_virustotal_api_key_here
ALIENVAULT_API_KEY=your_alienvault_api_key_here
URLSCAN_API_KEY=your_urlscan_api_key_here
GITHUB_TOKEN=your_github_personal_access_token_here


# Note: The tool will automatically detect these keys and enable the corresponding sources. If a key is missing, it gracefully skips that source without errors.



Usage

Basic Passive Enumeration

-Run all available passive OSINT sources (defaults to passive if no mode is specified):

    python3 main.py -d target.com -p



Active Brute-Forcing

-Skip OSINT and only brute-force using a custom wordlist:

    python3 main.py -d target.com -w wordlist.txt


Hybrid Mode + Intelligent Permutations

-Combine passive OSINT, active brute-forcing, and generate advanced naming variations:

    python3 main.py -d target.com -p -w wordlist.txt --permute


Stealth Mode (Proxy Rotation)

-Route all DNS and HTTP probing traffic through a proxy or a list of proxies to hide your IP:

    # Single proxy
    python3 main.py -d target.com -p --proxy http://user:pass@127.0.0.1:8080

    # Rotating proxy list (one per line in proxies.txt)
    python3 main.py -d target.com -p --proxy-file proxies.txt


Output Formatting

-Save the results to a file. The tool automatically formats the output based on the file extension:

    python3 main.py -d target.com -p -o results.txt   # Clean list of alive URLs (great for piping to nuclei/httpx)
    python3 main.py -d target.com -p -o results.csv   # Full table: Subdomain, IP, Status, Length, Title
    python3 main.py -d target.com -p -o results.json  # Structured JSON for programmatic use

Quiet Mode

-Suppress all terminal output except the final saved file (useful for cron jobs or background tasks):

    python3 main.py -d target.com -p -q -o results.txt


Output Examples

Terminal Table

                                        HTTP Probe Results                                         
┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Subdomain            ┃ IP            ┃ Status ┃  Length ┃ Title                                 ┃
┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┩
│ api.target.com       │ 104.21.58.244 │  200   │    4512 │ Target API Gateway                    │
│ dev.target.com       │ 172.67.166.73 │  401   │     679 │ 401 Unauthorized                      │
└──────────────────────┴───────────────┴────────┴─────────┴───────────────────────────────────────┘


CSV Export (results.csv)

subdomain,ip,status,length,redirect,title
api.target.com,104.21.58.244,200,4512,-,Target API Gateway
dev.target.com,172.67.166.73,401,679,-,401 Unauthorized

Disclaimer
---Subenum is designed for educational purposes and authorized penetration testing only.

    Always ensure you have explicit permission to scan the target domain.
    The authors are not responsible for any misuse or damage caused by this tool.
    Use responsibly and adhere to all applicable laws and regulations.

