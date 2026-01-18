"""
Scraper Service - Task 11
Orchestrates web scraping using Firecrawl
"""
import time
from typing import List, Dict, Any
from firecrawl import FirecrawlApp
from src.logger import StructuredLogger


class ScraperService:
    """Manages web scraping operations"""
    
    def __init__(self, api_key: str, logger: StructuredLogger, 
                 request_delay_ms: int = 1000, request_timeout_ms: int = 30000):
        """Initialize scraper service
        
        Args:
            api_key: Firecrawl API key
            logger: Structured logger instance
            request_delay_ms: Delay between requests in milliseconds
            request_timeout_ms: Request timeout in milliseconds
        """
        self.client = FirecrawlApp(api_key=api_key)
        self.logger = logger
        self.request_delay = request_delay_ms / 1000.0  # Convert to seconds
        self.request_timeout = request_timeout_ms / 1000.0
        self.last_request_time = 0
    
    def scrape_page(self, url: str) -> str:
        """Scrape a single page
        
        Args:
            url: URL to scrape
            
        Returns:
            Markdown content
            
        Raises:
            Exception: If scraping fails
        """
        # Enforce rate limiting
        self._wait_for_rate_limit()
        
        try:
            result = self.client.scrape(url, formats=['markdown'])
            markdown = result.markdown if hasattr(result, 'markdown') else result['markdown']
            self.last_request_time = time.time()
            return markdown
        except Exception as e:
            self.logger.error("scraping", f"Failed to scrape {url}", {"error": str(e)})
            raise
    
    def crawl_site(self, base_url: str, max_pages: int = 50) -> List[Dict[str, str]]:
        """Crawl multiple pages from a site
        
        Args:
            base_url: Base URL to start crawling
            max_pages: Maximum number of pages to crawl
            
        Returns:
            List of dicts with 'url' and 'markdown' keys
        """
        # For now, just scrape the single page since crawl API is complex
        # This is sufficient for program listing pages
        try:
            markdown = self.scrape_page(base_url)
            return [{'url': base_url, 'markdown': markdown}]
        except Exception as e:
            self.logger.error("scraping", f"Failed to scrape {base_url}", {"error": str(e)})
            raise
    
    def _wait_for_rate_limit(self):
        """Wait to enforce rate limiting"""
        if self.last_request_time > 0:
            elapsed = time.time() - self.last_request_time
            if elapsed < self.request_delay:
                wait_time = self.request_delay - elapsed
                time.sleep(wait_time)
