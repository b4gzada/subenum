# core/permutator.py
from rich.console import Console

console = Console()

def generate_permutations(subdomains: set, domain: str) -> set:
    """
    Advanced permutation engine. Generates intelligent naming variations 
    based on enterprise naming conventions, environments, and numbering schemes.
    """
    permutations = set()
    
    # Curated high-value words merged from your categorized text files
    words = [
        'admin', 'api', 'app', 'auth', 'aws', 'azure', 'backup', 'beta', 'billing', 'blog',
        'build', 'cache', 'canary', 'cart', 'cdn', 'cert', 'checkout', 'ci', 'client', 'cloud',
        'cluster', 'commerce', 'console', 'container', 'copy', 'core', 'crm', 'dashboard', 'data',
        'database', 'db', 'deploy', 'dev', 'developer', 'dns', 'docker', 'docs', 'download', 'edge',
        'email', 'employee', 'engine', 'erp', 'exchange', 'experiment', 'external', 'files', 'firewall',
        'frontend', 'ftp', 'functions', 'gateway', 'gcp', 'git', 'github', 'gitlab', 'grafana', 'grpc',
        'gw', 'health', 'help', 'helpdesk', 'hr', 'iam', 'images', 'img', 'internal', 'jenkins',
        'jobs', 'jwt', 'k8s', 'keys', 'kms', 'lab', 'lambda', 'legacy', 'live', 'loadbalancer',
        'log', 'login', 'logs', 'mail', 'mailing', 'manage', 'manager', 'media', 'memcached', 'mesh',
        'metrics', 'mfa', 'microservice', 'migration', 'mobile', 'mongo', 'monitor', 'mx', 'new',
        'newsletter', 'node', 'ns', 'oauth', 'office', 'old', 'openvpn', 'ops', 'operator', 'oracle',
        'partner', 'passport', 'payment', 'payments', 'pentest', 'platform', 'pod', 'portal', 'postgres',
        'preprod', 'preview', 'private', 'prod', 'production', 'prometheus', 'proto', 'proxy', 'public',
        'qa', 'redis', 'registry', 'release', 'remote', 'repo', 'rest', 'review', 'root', 'runner',
        'sandbox', 'scanner', 'search', 'secret', 'secure', 'security', 'serverless', 'service', 'session',
        'share', 'shop', 'siem', 'smtp', 'soc', 'splunk', 'sql', 'ssh', 'sso', 'staff', 'stage',
        'staging', 'static', 'status', 'storage', 'store', 'support', 'sync', 'system', 'temp', 'terraform',
        'test', 'token', 'tmp', 'uptime', 'upload', 'user', 'users', 'vault', 'verify', 'v1', 'v2',
        'v3', 'vpn', 'waf', 'web', 'webmail', 'wiki', 'wireguard'
    ]
    
    # Expanded separators including underscores
    separators = ['', '-', '.', '_']
    
    # Expanded numbering schemes including years, common instances, and padded zeros
    numbers = [
        '0', '00', '000', '1', '01', '001', '2', '02', '002', '3', '03', '003',
        '4', '04', '5', '05', '6', '06', '7', '07', '8', '08', '9', '09',
        '10', '11', '12', '13', '14', '15', '20', '21', '22', '23', '24', '25',
        '30', '31', '32', '40', '50', '60', '70', '80', '90', '99', '100', '101',
        '202', '2023', '2024', '2025', '2026', 'prod1', 'prod2', 'dev1', 'dev2',
        'test1', 'test2', 'api1', 'api2', 'web1', 'web2', 'db1', 'db2', 'node1', 'node2'
    ]
    
    # Specific environments for advanced recursive patterns
    envs = ['dev', 'staging', 'prod', 'test', 'old', 'new', 'backup', 'copy', 'legacy', 'uat', 'preprod']

    for sub in subdomains:
        # Extract the prefix (e.g., 'api' from 'api.target.com')
        parts = sub.rsplit(f".{domain}", 1)
        if len(parts) != 2:
            continue
            
        prefix = parts[0]
        
        # Skip the root domain itself
        if not prefix or prefix == domain:
            continue

        # 1. Basic Combinations: prefix + sep + word AND word + sep + prefix
        # Covers: api-dev, dev.api, admin-portal, api-v1, etc.
        for sep in separators:
            for word in words:
                permutations.add(f"{prefix}{sep}{word}.{domain}")
                permutations.add(f"{word}{sep}{prefix}.{domain}")
                
        # 2. Number Combinations: prefix + num OR prefix + sep + num
        # Covers: api1, api-01, api.dev.1, etc.
        for num in numbers:
            permutations.add(f"{prefix}{num}.{domain}")
            for sep in separators:
                permutations.add(f"{prefix}{sep}{num}.{domain}")

        # 3. Advanced Recursive Combinations 
        # Covers: api-dev-01, dev-api-v2, old-admin, backup-api, etc.
        # We limit this to prefixes <= 12 characters to prevent massive combinatorial explosion
        if len(prefix) <= 12: 
            for env in envs:
                for sep in ['-', '.', '_']:
                    # Pattern: prefix-env-num (e.g., api-dev-01, api.dev.1)
                    # We limit the number loop here to the first 24 entries to save memory
                    for num in numbers[:24]: 
                        permutations.add(f"{prefix}{sep}{env}{sep}{num}.{domain}")
                        # Pattern: env-prefix-num (e.g., dev-api-01, dev.api.1)
                        permutations.add(f"{env}{sep}{prefix}{sep}{num}.{domain}")
                    
                    # Pattern: prefix-env (e.g., api-dev, admin-old, legacy-api)
                    permutations.add(f"{prefix}{sep}{env}.{domain}")
                    permutations.add(f"{env}{sep}{prefix}.{domain}")

    return permutations