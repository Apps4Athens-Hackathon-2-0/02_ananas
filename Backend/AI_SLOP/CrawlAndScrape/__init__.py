"""
CrawlAndScrape module - Web crawling and scraping utilities.

This module provides tools for crawling websites and scraping information
about weather, traffic, events, and locations across the web.
"""

from .webcrawler.crawler import WebCrawler, DeepSearchCrawler
from .site_scraper.scraper import (
    WeatherScraper,
    TrafficScraper,
    EventScraper,
    LocationResolver
)

__all__ = [
    'WebCrawler',
    'DeepSearchCrawler',
    'WeatherScraper',
    'TrafficScraper',
    'EventScraper',
    'LocationResolver',
]
