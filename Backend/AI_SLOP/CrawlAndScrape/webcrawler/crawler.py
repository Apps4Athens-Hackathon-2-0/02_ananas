"""
Web crawler for gathering information from various sources.
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
import asyncio
import aiohttp
from datetime import datetime
import re
from urllib.parse import urljoin, urlparse


class WebCrawler:
    """Asynchronous web crawler for gathering information."""
    
    def __init__(self, max_depth: int = 2, max_pages: int = 10):
        """
        Initialize the web crawler.
        
        Args:
            max_depth: Maximum depth to crawl
            max_pages: Maximum number of pages to crawl
        """
        self.max_depth = max_depth
        self.max_pages = max_pages
        self.visited_urls = set()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    async def fetch_page(self, session: aiohttp.ClientSession, url: str) -> Optional[str]:
        """
        Fetch a single page asynchronously.
        
        Args:
            session: aiohttp session
            url: URL to fetch
            
        Returns:
            HTML content or None if failed
        """
        try:
            async with session.get(url, headers=self.headers, timeout=10) as response:
                if response.status == 200:
                    return await response.text()
        except Exception as e:
            print(f"Error fetching {url}: {e}")
        return None
    
    async def crawl_url(self, url: str, depth: int = 0) -> List[Dict[str, Any]]:
        """
        Crawl a URL and extract information.
        
        Args:
            url: URL to crawl
            depth: Current crawl depth
            
        Returns:
            List of extracted information dictionaries
        """
        if depth > self.max_depth or len(self.visited_urls) >= self.max_pages:
            return []
        
        if url in self.visited_urls:
            return []
        
        self.visited_urls.add(url)
        results = []
        
        async with aiohttp.ClientSession() as session:
            html = await self.fetch_page(session, url)
            if html:
                results.append({
                    "url": url,
                    "content": html,
                    "depth": depth,
                    "timestamp": datetime.now().isoformat()
                })
        
        return results
    
    async def crawl_multiple_urls(self, urls: List[str]) -> List[Dict[str, Any]]:
        """
        Crawl multiple URLs in parallel.
        
        Args:
            urls: List of URLs to crawl
            
        Returns:
            List of crawled page results
        """
        tasks = [self.crawl_url(url) for url in urls]
        results = await asyncio.gather(*tasks)
        
        # Flatten results
        flat_results = []
        for result_list in results:
            flat_results.extend(result_list)
        
        return flat_results
    
    def crawl_sync(self, urls: List[str]) -> List[Dict[str, Any]]:
        """
        Synchronous wrapper for crawling multiple URLs.
        
        Args:
            urls: List of URLs to crawl
            
        Returns:
            List of crawled page results
        """
        return asyncio.run(self.crawl_multiple_urls(urls))


class DeepSearchCrawler(WebCrawler):
    """Extended crawler for deep searches when standard APIs fail."""
    
    def __init__(self):
        super().__init__(max_depth=3, max_pages=20)
    
    async def search_for_pattern(
        self, 
        urls: List[str], 
        patterns: List[str],
        context_keywords: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for specific patterns in crawled pages.
        
        Args:
            urls: URLs to search
            patterns: Regex patterns to search for
            context_keywords: Additional keywords for context
            
        Returns:
            List of matches with context
        """
        crawled_pages = await self.crawl_multiple_urls(urls)
        matches = []
        
        for page in crawled_pages:
            html = page.get("content", "")
            soup = BeautifulSoup(html, 'html.parser')
            text = soup.get_text()
            
            for pattern in patterns:
                regex = re.compile(pattern, re.IGNORECASE | re.MULTILINE)
                found_matches = regex.finditer(text)
                
                for match in found_matches:
                    # Extract context around the match
                    start = max(0, match.start() - 200)
                    end = min(len(text), match.end() + 200)
                    context = text[start:end]
                    
                    matches.append({
                        "url": page["url"],
                        "pattern": pattern,
                        "match": match.group(),
                        "context": context,
                        "timestamp": page["timestamp"]
                    })
        
        return matches
    
    def search_sync(
        self, 
        urls: List[str], 
        patterns: List[str],
        context_keywords: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Synchronous wrapper for pattern search.
        
        Args:
            urls: URLs to search
            patterns: Regex patterns to search for
            context_keywords: Additional keywords for context
            
        Returns:
            List of matches with context
        """
        return asyncio.run(self.search_for_pattern(urls, patterns, context_keywords))
