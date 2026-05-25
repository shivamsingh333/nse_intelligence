import os
import sys
import feedparser
from fastmcp import FastMCP

# Path fix to allow global cross-folder imports smoothly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ingestion.price_fetcher import PriceFetcher

mcp = FastMCP("NSE_Stock_Intelligence")
fetcher = PriceFetcher()

RSS_FEEDS = {
    "corporate_announcement": "https://nsearchives.nseindia.com/content/RSS/corporate_announcement.xml",
    "financial_results": "https://nsearchives.nseindia.com/content/RSS/financial_results.xml"
}

@mcp.tool()
def fetch_rss(category: str) -> list:
    url = RSS_FEEDS.get(category)
    if not url:
        return []
    feed = feedparser.parse(url)
    return [{
        "title": item.get("title", ""),
        "pubDate": item.get("published", ""),
        "description": item.get("description", ""),
        "link": item.get("link", "")
    } for item in feed.entries[:5]]

@mcp.tool()
def get_quote(symbol: str) -> dict:
    return fetcher.get_live_quote(symbol)