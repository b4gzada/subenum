# utils/output.py
import json
import csv
from pathlib import Path
from rich.console import Console

console = Console()

def save_results(results: list[dict], output_path: Path):
    """
    Saves the probed subdomains to a file based on the file extension.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    suffix = output_path.suffix.lower()
    
    try:
        if suffix == '.txt':
            # TXT: Clean, readable format with URL, IP, Status, Length, and Title
            with open(output_path, 'w', encoding='utf-8') as f:
                # Optional header for readability
                f.write("URL | IP | Status | Length | Title\n")
                f.write("-" * 90 + "\n")
                
                for r in results:
                    if r['status'] > 0: # Only save alive subdomains
                        url = f"https://{r['subdomain']}"
                        # Clean up the title to prevent line breaks in the text file
                        clean_title = r['title'].replace('\n', ' ').replace('\r', ' ').strip()
                        
                        f.write(f"{url:<35} | {r['ip']:<15} | {r['status']:<6} | {str(r['length'])+'B':<8} | {clean_title}\n")
                        
        elif suffix == '.csv':
            # CSV: Full structured data for Excel/reporting
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['subdomain', 'ip', 'status', 'length', 'redirect', 'title']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for r in results:
                    writer.writerow(r)
                    
        elif suffix == '.json':
            # JSON: Full structured data for scripts/databases
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=4)
                
        else:
            console.print(f"[red][!] Unsupported extension: {suffix}. Defaulting to .txt[/red]")
            suffix = '.txt'
            save_results(results, output_path.with_suffix('.txt'))
            return
            
        console.print(f"[bold green][+] Successfully saved results to {output_path}[/bold green]")
        
    except Exception as e:
        console.print(f"[red][!] Failed to save results: {e}[/red]")