"""
Site scraper module - Specialized web scrapers.

This module provides specialized scrapers for extracting structured
information from various sources including weather sites, traffic
sources, event calendars, and location databases.
"""

from .scraper import (
    WeatherScraper,
    TrafficScraper,
    EventScraper,
    LocationResolver
)

__all__ = [
    'WeatherScraper',
    'TrafficScraper',
    'EventScraper',
    'LocationResolver',
]
