import requests
import feedparser
from bs4 import BeautifulSoup
import time

def fetch_yahoo_finance_rss(ticker="VTI"):
    """
    Fetches news from Yahoo Finance RSS for a specific ticker.
    """
    url = f"https://finance.yahoo.com/rss/headline?s={ticker}"
    feed = feedparser.parse(url)
    
    articles = []
    for entry in feed.entries[:8]: # Limit to avoid taking too much time
        try:
            link = entry.link
            
            # Scrape article content
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            resp = requests.get(link, headers=headers, timeout=10)
            soup = BeautifulSoup(resp.content, "html.parser")
            
            # Very basic extraction (depends on website structure, Yahoo finance text is often in 'div' with class 'caas-body')
            paragraphs = soup.find_all("p")
            text_content = " ".join([p.get_text() for p in paragraphs if len(p.get_text()) > 20])
            
            # Fallback if too short
            if len(text_content) < 100:
                text_content = entry.summary if hasattr(entry, 'summary') else entry.title
                
            articles.append({
                "title": entry.title,
                "url": link,
                "published": entry.published if hasattr(entry, 'published') else "",
                "raw_content": text_content[:3000] # truncate to avoid huge payload
            })
        except Exception as e:
            print(f"Failed to fetch {link}: {e}")
            
    return articles

def fetch_general_market_news():
    """
    Fetches general market news from predefined RSS feeds (e.g. CNBC).
    """
    url = "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664"
    feed = feedparser.parse(url)
    articles = []
    
    for entry in feed.entries[:5]: 
        try:
            link = entry.link
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            resp = requests.get(link, headers=headers, timeout=10)
            soup = BeautifulSoup(resp.content, "html.parser")
            paragraphs = soup.find_all("p")
            text_content = " ".join([p.get_text() for p in paragraphs if len(p.get_text()) > 20])
            
            if len(text_content) < 100:
                text_content = entry.summary if hasattr(entry, 'summary') else entry.title
                
            articles.append({
                "title": entry.title,
                "url": link,
                "published": entry.published if hasattr(entry, 'published') else "",
                "raw_content": text_content[:3000]
            })
        except Exception as e:
            print(f"Failed to fetch {link}: {e}")
            
    return articles

def build_news_corpus(tickers):
    corpus = []
    corpus.extend(fetch_general_market_news())
    for t in tickers:
        corpus.extend(fetch_yahoo_finance_rss(t))
    
    # Deduplicate by URL
    seen = set()
    unique_corpus = []
    for item in corpus:
        if item["url"] not in seen:
            unique_corpus.append(item)
            seen.add(item["url"])
            
    return unique_corpus
