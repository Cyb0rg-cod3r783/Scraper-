"""
HTML fetching module with hybrid approach (requests + Playwright fallback).
"""
import logging
from typing import Optional
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

import config

logger = logging.getLogger(__name__)


class Fetcher:
    """Hybrid HTML fetcher with requests and Playwright fallback."""
    
    def __init__(self):
        """Initialize fetcher with configuration."""
        self.timeout = config.REQUEST_TIMEOUT
        self.min_content_length = config.MIN_CONTENT_LENGTH
        self.user_agent = config.USER_AGENT
        self.playwright_timeout = config.PLAYWRIGHT_TIMEOUT
        self.playwright_headless = config.PLAYWRIGHT_HEADLESS
    
    def fetch(self, url: str) -> Optional[str]:
        """
        Fetch HTML content using hybrid approach.
        
        Args:
            url: Target URL to fetch
            
        Returns:
            HTML content as string, or None if fetch fails
        """
        logger.info(f"Fetching URL: {url}")
        
        # Try requests first
        html = self._fetch_with_requests(url)
        
        if html and self._is_content_valid(html, url):
            logger.info(f"Successfully fetched with requests: {url}")
            return html
        
        # Fallback to Playwright
        logger.warning(f"Activating Playwright fallback for: {url}")
        html = self._fetch_with_playwright(url)
        
        if html:
            logger.info(f"Successfully fetched with Playwright: {url}")
            return html
        
        logger.error(f"Failed to fetch URL: {url}")
        return None
    
    def _fetch_with_requests(self, url: str) -> Optional[str]:
        """
        Fetch HTML using requests library.
        
        Args:
            url: Target URL
            
        Returns:
            HTML content or None
        """
        try:
            headers = {'User-Agent': self.user_agent}
            response = requests.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            logger.warning(f"Requests fetch failed for {url}: {e}")
            return None
    
    def _fetch_with_playwright(self, url: str) -> Optional[str]:
        """
        Fetch HTML using Playwright (JavaScript rendering).
        
        Args:
            url: Target URL
            
        Returns:
            HTML content or None
        """
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.playwright_headless)
                page = browser.new_page()
                page.goto(url, timeout=self.playwright_timeout, wait_until='domcontentloaded')
                html = page.content()
                browser.close()
                return html
        except PlaywrightTimeout as e:
            logger.error(f"Playwright timeout for {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Playwright fetch failed for {url}: {e}")
            return None
    
    def _is_content_valid(self, html: str, url: str) -> bool:
        """
        Validate if fetched content is sufficient.
        
        Args:
            html: HTML content
            url: Source URL
            
        Returns:
            True if content is valid, False otherwise
        """
        # Check content length
        if len(html) < self.min_content_length:
            logger.warning(f"Content too small ({len(html)} bytes) for {url}")
            return False
        
        # Check for key sections
        soup = BeautifulSoup(html, 'html.parser')
        text_content = soup.get_text().lower()
        
        key_terms = ['admission', 'requirement', 'application', 'graduate']
        if not any(term in text_content for term in key_terms):
            logger.warning(f"Missing key admission sections for {url}")
            return False
        
        return True
