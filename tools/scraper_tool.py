import requests
from bs4 import BeautifulSoup
from langchain.tools import tool
from utils.parser import clean_text, truncate_text
from utils.logger import get_logger

logger = get_logger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )
}


@tool("web_scraper", return_direct=False)
def scraper_tool(url: str) -> str:
    """
    Scrape and extract the main readable text content from a given webpage URL.
    Use this when you have a specific URL (e.g. from search results) and need
    the full article/page content rather than just a snippet.
    Input should be a single valid URL string.
    """
    try:
        logger.info(f"Scraping URL: {url}")
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.content, "html.parser")

        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "iframe"]):
            tag.decompose()

        candidates = soup.find_all(["article", "main"])
        if candidates:
            text = " ".join(c.get_text(separator=" ", strip=True) for c in candidates)
        else:
            paragraphs = soup.find_all("p")
            text = " ".join(p.get_text(separator=" ", strip=True) for p in paragraphs)

        text = clean_text(text)

        if not text or len(text) < 100:
            return f"Could not extract meaningful content from {url}. Page may be JS-rendered or blocked."

        return truncate_text(text, max_chars=5000)

    except requests.exceptions.Timeout:
        return f"Scraping timed out for {url}"
    except requests.exceptions.RequestException as e:
        logger.error(f"Scraping failed for {url}: {e}")
        return f"Failed to scrape {url}: {str(e)}"
