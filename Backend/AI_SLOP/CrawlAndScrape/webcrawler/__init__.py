"""
Webcrawler module - Async web crawling functionality.

This module provides asynchronous web crawlers for gathering data
from multiple sources in parallel.
"""

from .crawler import WebCrawler, DeepSearchCrawler

__all__ = [
    'WebCrawler',
    'DeepSearchCrawler',
]
