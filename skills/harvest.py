
import os
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from urllib.parse import urljoin, urlparse
import logging

# Logging
logging.basicConfig(level=logging.INFO, format='[%(levelname)s] %(message)s')
logger = logging.getLogger("harvest")

# CONFIGURATION
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../"))
KB_ROOT = os.path.join(REPO_ROOT, ".heiwa/kb")

TARGETS = {
    # CORE FRAMEWORK
    "fastapi": "https://fastapi.tiangolo.com/",
    "pydantic": "https://docs.pydantic.dev/latest/",
    "uvicorn": "https://www.uvicorn.org/",

    # UTILITIES
    "requests": "https://requests.readthedocs.io/en/latest/",
    "psycopg2": "https://www.psycopg.org/docs/", 

    # INFRASTRUCTURE (Keep these)
    "railway": "https://docs.railway.com/",
    "antigravity": "https://antigravity.google/docs/home"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

def clean_html(soup):
    """Remove navs, footers, scripts, styles."""
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
        tag.decompose()
    
    # Remove elements by class that are typically noise
    noise_classes = ["sidebar", "navigation", "menu", "footer", "cookie-banner", "ad"]
    for cls in noise_classes:
        for tag in soup.find_all(class_=lambda x: x and cls in x.lower()):
            tag.decompose()
            
    return soup

def save_page(name, url, content):
    """Save content to file."""
    try:
        parsed = urlparse(url)
        path = parsed.path.strip("/")
        if not path:
            path = "index"
        
        # Sanitize path
        path = path.replace("/", "_")
        
        filename = f"{name}_{path}.md"
        filepath = os.path.join(KB_ROOT, filename)
        
        if not os.path.exists(KB_ROOT):
            os.makedirs(KB_ROOT)
            
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"--- \nurl: {url}\nsource: {name}\n---\n\n")
            f.write(content)
        
        logger.info(f"Saved: {filepath}")
        return True
    except Exception as e:
        logger.error(f"Failed to save {url}: {e}")
        return False

def scrape(name, start_url):
    """Scrape a target recursively."""
    parsed_start = urlparse(start_url)
    filter_domain = parsed_start.netloc
    
    visited = set()
    queue = [start_url]
    
    logger.info(f"Starting scrape for {name} [recursive] - Domain: {filter_domain}")
    
    # Safety limit to prevent infinite loops or huge downloads
    count = 0
    MAX_PAGES = 50 
    
    while queue and count < MAX_PAGES:
        url = queue.pop(0)
        if url in visited:
            continue
        
        visited.add(url)
        
        try:
            logger.info(f"Fetching: {url}")
            response = requests.get(url, headers=HEADERS, timeout=10)
            if response.status_code != 200:
                logger.warning(f"Status {response.status_code} for {url}")
                continue
            
            soup = BeautifulSoup(response.text, "html.parser")
            
            # Extract links before cleaning
            for a in soup.find_all("a", href=True):
                href = a["href"]
                full_url = urljoin(url, href)
                parsed_full = urlparse(full_url)
                
                # Same domain and scheme check
                if parsed_full.netloc == filter_domain and parsed_full.scheme in ["http", "https"]:
                    # clean hash
                    full_url_clean = full_url.split("#")[0]
                    # Avoid duplicates in queue
                    if full_url_clean not in visited and full_url_clean not in queue:
                        # Optional: Check if it's still under the start path if stricter scoping needed
                        # For docs sites, usually we want the whole subdomain/path
                        queue.append(full_url_clean)

            # Clean and Convert
            soup = clean_html(soup)
            markdown = md(str(soup), heading_style="ATX")
            
            # Save
            save_page(name, url, markdown)
            count += 1
                
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
    
    logger.info(f"Finished {name}: {count} pages.")

if __name__ == "__main__":
    if not os.path.exists(KB_ROOT):
        os.makedirs(KB_ROOT)
        
    for name, url in TARGETS.items():
        scrape(name, url)
