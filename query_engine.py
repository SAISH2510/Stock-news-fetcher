import random
from analyzer import analyze_etf, ETF_MAPPING

def normalize_query(query: str):
    query = query.lower()
    
    # 1. Direct Ticker matching
    for ticker in ETF_MAPPING.keys():
        if ticker.lower() in query:
            return ticker
            
    # 2. Keyword matching
    scores = {ticker: 0 for ticker in ETF_MAPPING.keys()}
    
    for ticker, keywords in ETF_MAPPING.items():
        for kw in keywords:
            if kw.lower() in query:
                scores[ticker] += 1
                
    # Handle some broad aliases
    if "vanguard" in query or "fidelity" in query:
        scores["SPY"] += 1
    if "invesco" in query:
        scores["QQQ"] += 1
    if "regulatory" in query:
        scores["XLF"] += 1
        
    best_ticker = max(scores, key=scores.get)
    if scores[best_ticker] > 0:
        return best_ticker
        
    return "UNKNOWN"

def generate_dynamic_explanation(analysis):
    trend_val = analysis['price_trend']
    change = analysis['change']
    name = analysis['etf_name']
    reasons = analysis['top_reasons']
    
    if trend_val == "Up":
        templates = [
            f"The {name} ETF is seeing positive momentum today, up by {change:.2f}.",
            f"Market data shows {name} trading higher today with a gain of {change:.2f}.",
            f"{name} has gained ground recently, rising by {change:.2f}."
        ]
    elif trend_val == "Down":
        templates = [
            f"The {name} ETF is facing downward pressure today, dropping by {abs(change):.2f}.",
            f"{name} has slipped recently, posting a loss of {abs(change):.2f}.",
            f"Currently, {name} is trading in the red, down {abs(change):.2f}."
        ]
    else:
        templates = [
            f"The {name} ETF is trading flat today with negligible movement.",
            f"{name} is holding steady right now.",
            f"We aren't seeing significant price action for {name} today."
        ]
        
    explanation = random.choice(templates)
    
    if reasons:
        transition = random.choice([
            " This action is likely influenced by recent headlines, such as: ",
            " Our news signals point to this development: ",
            " A major contributing factor from our feeds is: "
        ])
        explanation += transition + f"'{reasons[0]}'."
        if len(reasons) > 1:
            explanation += f" Furthermore, '{reasons[1]}' is also driving sentiment."
    else:
        explanation += " Our scanners haven't picked up any distinct breaking news driving this specific ETF today."
        
    return explanation

def process_query(user_query: str):
    ticker = normalize_query(user_query)
    
    if ticker == "UNKNOWN":
        return {
            "error": "I couldn't identify a specific ETF for your query. Try asking about Tech (QQQ, XLK), Finance (XLF), or the Broad Market (SPY).",
            "query": user_query
        }
        
    analysis = analyze_etf(ticker)
    
    if "error" in analysis:
        return {"error": analysis["error"], "query": user_query}
        
    explanation = generate_dynamic_explanation(analysis)
        
    return {
        "query": user_query,
        "analysis": analysis,
        "explanation": explanation
    }

if __name__ == "__main__":
    print(process_query("Why is the Invesco QQQ ETF down today?"))
