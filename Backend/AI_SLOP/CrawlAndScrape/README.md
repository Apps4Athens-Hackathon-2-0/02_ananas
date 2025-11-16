# CrawlAndScrape Module

## Quick Overview
Web crawling and scraping utilities for gathering information when APIs are unavailable.

## How It Works
Asynchronous crawlers fetch web pages in parallel, while specialized scrapers extract structured data from various sources.

## Key Components

### `webcrawler/`
Asynchronous web crawling:
- **WebCrawler** - Basic async crawler
- **DeepSearchCrawler** - Extended crawler with pattern matching
- Parallel page fetching
- Configurable depth and page limits

### `site_scraper/`
Specialized data extractors:
- **WeatherScraper** - Extracts weather from meteo.gr and others
- **TrafficScraper** - Scrapes road closures and traffic info
- **EventScraper** - Finds events from various sources
- **LocationResolver** - Resolves location name variations

## Usage

```python
from AI_SLOP.CrawlAndScrape import WeatherScraper, DeepSearchCrawler

# Use a scraper
weather = WeatherScraper()
data = weather.search_weather_generic("Athens")

# Use the crawler
crawler = DeepSearchCrawler()
results = crawler.search_sync(
    urls=["https://example.com"],
    patterns=[r"temperature.*?\d+"]
)
```

## Technical Details

### WebCrawler
- **Async/Await** - aiohttp for parallel requests
- **Configurable** - Max depth, max pages, timeout
- **Robust** - Error handling and retry logic
- **User Agent** - Mimics real browser

### Scrapers
- **BeautifulSoup** - HTML parsing
- **Regex Patterns** - Text extraction
- **Context Extraction** - Gets surrounding text
- **Multi-source** - Tries multiple websites

## Configuration

```python
crawler = DeepSearchCrawler()
# max_depth=3 (how deep to crawl)
# max_pages=20 (max pages to fetch)
```

From `.env`:
```env
MAX_CRAWL_DEPTH=2
MAX_CRAWL_PAGES=10
CRAWL_TIMEOUT=10
```

## Data Sources

### Weather
- meteo.gr
- weather.com
- Other weather sites

### Traffic
- ypodomes.com (infrastructure)
- traffic.gr
- News sites

### Events
- greekfestival.gr
- viva.gr
- athinorama.gr

### Λαϊκές
- Static schedule database
- Municipality websites
- Community sources

## Architecture

```
Agent requests data
    ↓
Scraper activated
    ↓
Crawler fetches pages
    ↓
BeautifulSoup parses HTML
    ↓
Pattern matching extracts data
    ↓
Structured data returned
```

## Async Flow

```python
async def crawl_multiple_urls(urls):
    # Create tasks for parallel execution
    tasks = [crawl_url(url) for url in urls]
    
    # Wait for all to complete
    results = await asyncio.gather(*tasks)
    
    return results
```

See [parent README](../README.md) for full documentation.
