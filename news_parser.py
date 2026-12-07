import feedparser
from bs4 import BeautifulSoup
import requests
from database import get_db_connection

RSS_FEEDS = [
    "https://economictimes.indiatimes.com/markets/rssfeeds/2146842.cms", # ET Markets
    "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664", # CNBC Finance
    "http://feeds.reuters.com/reuters/businessNews",
    "https://feeds.a.dj.com/rss/RSSMarketsMain.xml", # WSJ Markets
    "https://www.investing.com/rss/news_25.rss", # Investing.com Tech
    "https://www.investing.com/rss/news_14.rss" # Investing.com Finance
]

MACRO_KEYWORDS = ["inflation", "interest rates", "fed", "recession", "gdp", "cpi", "powell", "fomc"]
SECTOR_KEYWORDS = ["tech", "ai", "semiconductor", "energy", "healthcare", "banking", "finance", "cloud", "software"]
MARKET_KEYWORDS = ["nasdaq", "stock market", "dow jones", "s&p 500", "spx", "bull", "bear", "rally", "selloff"]

def categorize_news(title):
    title_lower = title.lower()
    categories = []
    
    if any(kw in title_lower for kw in MACRO_KEYWORDS):
        categories.append("Macro")
    if any(kw in title_lower for kw in SECTOR_KEYWORDS):
        categories.append("Sector")
    if any(kw in title_lower for kw in MARKET_KEYWORDS):
        categories.append("Market")
        
    return categories

def extract_tags(title):
    # Simple tagging based on keywords combined
    all_kws = MACRO_KEYWORDS + SECTOR_KEYWORDS + MARKET_KEYWORDS
    title_lower = title.lower()
    tags = [kw for kw in all_kws if kw in title_lower]
    return tags

def parse_rss_feeds():
    conn = get_db_connection()
    c = conn.cursor()
    
    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:10]: # Top 10 from each feed
                title = entry.title
                link = entry.link
                
                categories = categorize_news(title)
                tags = extract_tags(title)
                
                cat_str = ",".join(categories) if categories else "General"
                tag_str = ",".join(tags)
                
                c.execute('''
                    INSERT OR IGNORE INTO news_articles (title, link, category, tags)
                    VALUES (?, ?, ?, ?)
                ''', (title, link, cat_str, tag_str))
        except Exception as e:
            print(f"Error parsing feed {feed_url}: {e}")
            
    conn.commit()
    conn.close()

if __name__ == "__main__":
    parse_rss_feeds()
