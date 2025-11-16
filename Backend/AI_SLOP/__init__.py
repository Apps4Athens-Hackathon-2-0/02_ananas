"""
AI_SLOP - AI-powered location information agent.

This package provides an intelligent agent for gathering location-based information
including weather, events, traffic, and λαϊκές (street markets) for Athens, Greece.
"""

__version__ = "1.0.0"
__author__ = "Team Ananas"

# Import main components for package-level access
from .AGENT.agent import InformationAgent, create_agent
from .CrawlAndScrape.webcrawler.crawler import WebCrawler, DeepSearchCrawler
from .CrawlAndScrape.site_scraper.scraper import (
    WeatherScraper,
    TrafficScraper,
    EventScraper,
    LocationResolver
)

__all__ = [
    'InformationAgent',
    'create_agent',
    'WebCrawler',
    'DeepSearchCrawler',
    'WeatherScraper',
    'TrafficScraper',
    'EventScraper',
    'LocationResolver',
]
