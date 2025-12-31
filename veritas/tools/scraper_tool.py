import json
import re
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from crewai_tools import tool
from veritas.config import Config, logger

@tool("web_scraper_tool")
def web_scraper_tool(url: str) -> str:
    """
    Scrapes a single webpage using a headless browser (Playwright) to extract:
    text content, author, and publication date. Handles JS-heavy sites and anti-bot protections.
    Input: A valid URL string.
    Output: A JSON string with keys: 'url', 'content', 'author', 'date'.
    """
    if not url:
        return json.dumps({"error": "No URL provided"})

    logger.info(f"Scraping URL (Playwright): {url}")

    try:
        with sync_playwright() as p:
            # Launch browser with arguments to appear as a real desktop user
            browser = p.chromium.launch(headless=True, args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox' 
            ])
            
            # Create context with a realistic user agent and viewport
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                timezone_id='America/New_York'
            )
            
            page = context.new_page()
            
            # Block unnecessary resources to speed up loading
            # We keep scripts/XHR because news sites often need them for content
            page.route("**/*", lambda route: route.abort() 
                if route.request.resource_type in ["image", "media", "font", "stylesheet"] 
                else route.continue_()
            )

            try:
                # Go to page and wait for content to load
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                # Wait for specific selectors that indicate article body (optional but helpful)
                # We wait a small amount of time for hydration
                page.wait_for_timeout(2000) 
                
                content_html = page.content()
                
            except PlaywrightTimeoutError:
                logger.warning(f"Timeout loading {url}, attempting partial extraction.")
                content_html = page.content() # Try to get whatever loaded
            except Exception as e:
                logger.error(f"Playwright navigation failed: {e}")
                browser.close()
                return json.dumps({"url": url, "error": f"Navigation failed: {str(e)}"})

            browser.close()

        # ---------------------------------------------------------
        # Parsing Logic (BeautifulSoup + JSON-LD)
        # ---------------------------------------------------------
        soup = BeautifulSoup(content_html, 'lxml')

        # 1. Extract JSON-LD Metadata (Best source for news)
        json_ld_data = {}
        ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in ld_scripts:
            try:
                if not script.string: continue
                data = json.loads(script.string)
                if isinstance(data, list): data = data[0]
                
                # Look for Article types
                obj_type = data.get('@type')
                if isinstance(obj_type, list): obj_type = obj_type[0]
                
                if obj_type in ['Article', 'NewsArticle', 'BlogPosting', 'Report', 'OpinionNewsArticle']:
                    json_ld_data = data
                    break
            except (json.JSONDecodeError, AttributeError):
                continue

        # 2. Clean and Extract Text
        # Remove navigation, ads, headers, footers
        for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'noscript', 'iframe', 'ad', 'form', 'button', 'input', 'svg']):
            tag.decompose()
        
        # Specific cleanup for common noise classes
        for div in soup.find_all("div", class_=re.compile(r'(ad-|banner|promo|related|social|menu|cookie|popup)')):
            div.decompose()

        cleaned_text = soup.get_text(separator=' ', strip=True)
        cleaned_text = ' '.join(cleaned_text.split()) # Normalize whitespace
        cleaned_text = cleaned_text[:25000] # Truncate

        if len(cleaned_text) < 200:
             return json.dumps({
                "url": url, 
                "error": "Blocked or Empty content", 
                "content": "Warning: Content extraction failed. The site might require a captcha or has strict blocking."
            })

        # 3. Extract Metadata (JSON-LD -> Meta Tags -> Fallback)
        
        # Author
        author = "Unknown"
        if 'author' in json_ld_data:
            a_data = json_ld_data['author']
            if isinstance(a_data, list): a_data = a_data[0]
            if isinstance(a_data, dict): author = a_data.get('name', 'Unknown')
            elif isinstance(a_data, str): author = a_data
        
        if author == "Unknown":
            author = (
                soup.find("meta", {"name": "author"}) or 
                soup.find("meta", {"property": "article:author"}) or
                soup.find("meta", {"name": "twitter:creator"})
            )
            if author and hasattr(author, 'get'):
                author = author.get("content")
            elif not isinstance(author, str):
                author = "Unknown"

        # Date
        date = "Unknown"
        if 'datePublished' in json_ld_data:
            date = json_ld_data['datePublished']
        elif 'dateCreated' in json_ld_data:
            date = json_ld_data['dateCreated']
            
        if date == "Unknown":
            date_meta = (
                soup.find("meta", {"property": "article:published_time"}) or
                soup.find("meta", {"name": "date"}) or
                soup.find("time")
            )
            if date_meta:
                date = date_meta.get("content") or date_meta.get("datetime") or date_meta.get_text()
            
            if not isinstance(date, str): date = "Unknown"

        result = {
            "url": url,
            "content": cleaned_text,
            "author": str(author),
            "date": str(date)
        }
        
        return json.dumps(result, indent=2)

    except Exception as e:
        logger.error(f"Scraper tool failed for {url}: {e}")
        return json.dumps({"url": url, "error": str(e)})