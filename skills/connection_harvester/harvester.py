
import os
import requests
import time
import logging
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from urllib.parse import urljoin, urlparse, urlsplit

# Logging Setup
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger("harvester")

# CONFIGURATION
# Determine KB_ROOT relative to this script location
# path: skills/connection_harvester/harvester.py -> repo_root/kb
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
KB_ROOT = os.path.join(REPO_ROOT, "kb")

HEADERS = {
    'User-Agent': 'Heiwa-Limited-Orchestrator/1.0 (Research/Documentation Bot)'
}

# TARGETS (Name: Entry URL)
TARGETS = {
    "railway": "https://docs.railway.com/",
    # "antigravity": "https://antigravity.google/docs/home", # Warning: heavily JS based usually.
    # "codex": "https://platform.openai.com/docs/guides/code-generation",
    # "cursor_agents": "https://docs.cursor.com/advanced/parallel-agents",
}

def clean_filename(url):
    """Converts a URL to a safe filename."""
    path = urlsplit(url).path
    if path == "/" or path == "":
        return "index.md"
    
    # Strip leading slash and replace safe chars
    safe_path = path.strip("/").replace("/", "_").replace("-", "_")
    
    # Validation/Safety
    if not safe_path:
        return "index.md"
        
    if not safe_path.endswith(".md"):
        safe_path += ".md"
        
    return safe_path

def scrape_recursive(base_url, target_name, max_pages=50):
    visited = set()
    queue = [base_url]
    
    save_dir = os.path.join(KB_ROOT, target_name)
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    logger.info(f"--- STARTING HARVEST: {target_name.upper()} ---")
    logger.info(f"Target Dir: {save_dir}")

    pages_scraped = 0
    domain = urlparse(base_url).netloc

    while queue and pages_scraped < max_pages:
        current_url = queue.pop(0)
        
        # Normalize URL (strip fragment)
        if "#" in current_url:
            current_url = current_url.split("#")[0]

        if current_url in visited:
            continue
        visited.add(current_url)

        try:
            logger.info(f"[{pages_scraped+1}/{max_pages}] Fetching: {current_url}")
            resp = requests.get(current_url, headers=HEADERS, timeout=10)
            
            if resp.status_code != 200:
                logger.warning(f"    [SKIP] Status {resp.status_code}")
                continue
            
            # Check content type
            ct = resp.headers.get('content-type', '').lower()
            if 'text/html' not in ct:
                logger.warning(f"    [SKIP] Non-HTML content: {ct}")
                continue

            soup = BeautifulSoup(resp.content, "html.parser")
            
            # 1. CLEAN & SAVE
            # Focus on <main> or <article> to avoid nav/footer noise
            content_node = soup.find('main') or soup.find('article') or soup.body
            
            # Remove scripts and styles
            for s in content_node(["script", "style", "nav", "footer", "header"]):
                s.decompose()

            markdown_content = md(str(content_node), heading_style="ATX")
            
            filename = clean_filename(current_url)
            file_path = os.path.join(save_dir, filename)
            
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(f"Source: {current_url}\n")
                f.write(f"Retrieved: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(markdown_content)
                
            pages_scraped += 1

            # 2. DISCOVER LINKS (Recursive Step)
            # Only queue links that start with the base_url (strict scoping)
            # And belong to same domain
            for a in soup.find_all('a', href=True):
                link = urljoin(current_url, a['href'])
                
                # Validation
                parsed_link = urlparse(link)
                if parsed_link.netloc != domain:
                    continue
                
                if not link.startswith(base_url):
                    continue

                if "#" in link: 
                    link = link.split("#")[0]
                
                if link not in visited and link not in queue:
                    queue.append(link)
            
            # Rate limit
            time.sleep(1.0)

        except Exception as e:
            logger.error(f"    [ERR] Failed {current_url}: {e}")

    logger.info(f"--- COMPLETED {target_name.upper()} ({pages_scraped} pages) ---")

if __name__ == "__main__":
    if not os.path.exists(KB_ROOT):
        os.makedirs(KB_ROOT)
        
    for name, url in TARGETS.items():
        scrape_recursive(url, name)
