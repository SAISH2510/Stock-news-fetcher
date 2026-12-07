from database import get_db_connection

ETF_MAPPING = {
    "QQQ": ["nasdaq", "tech", "ai", "semiconductor", "software", "apple", "microsoft"],
    "SPY": ["s&p 500", "stock market", "recession", "interest rates", "inflation"],
    "XLK": ["tech", "semiconductor", "software", "cloud"],
    "XLF": ["banking", "finance", "interest rates", "fed"]
}

def analyze_etf(ticker):
    conn = get_db_connection()
    c = conn.cursor()
    
    c.execute("SELECT * FROM etf_data WHERE ticker=?", (ticker,))
    etf_row = c.fetchone()
    
    if not etf_row:
        return {"error": f"No data found for {ticker}"}
        
    price = etf_row['price']
    change_24h = etf_row['change_24h']
    
    # Find relevant news
    keywords = ETF_MAPPING.get(ticker, [])
    
    query_parts = []
    for kw in keywords:
        query_parts.append(f"tags LIKE '%{kw}%'")
        
    news_query = "SELECT * FROM news_articles"
    if query_parts:
        news_query += " WHERE " + " OR ".join(query_parts)
    news_query += " ORDER BY published_at DESC LIMIT 5"
    
    c.execute(news_query)
    news_rows = c.fetchall()
    
    # Aggregate signals
    categories_count = {"Macro": 0, "Sector": 0, "Market": 0, "General": 0}
    top_reasons = []
    
    for row in news_rows:
        cats = row['category'].split(',')
        for cat in cats:
            if cat in categories_count:
                categories_count[cat] += 1
            else:
                if cat:
                    categories_count["General"] += 1
                
        top_reasons.append(row['title'])
        
    confidence = min(100, len(news_rows) * 20)
    
    trend = "Up" if change_24h > 0 else "Down" if change_24h < 0 else "Flat"
    
    analysis = {
        "etf_name": ticker,
        "price_trend": trend,
        "price": price,
        "change": change_24h,
        "top_reasons": top_reasons,
        "key_signals": {
            "news_counts": len(news_rows),
            "categories": categories_count
        },
        "confidence_score": confidence
    }
    
    conn.close()
    return analysis
