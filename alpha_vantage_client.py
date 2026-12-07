import os
import requests

def get_asset_info(symbol):
    """
    Detects if the symbol is a Stock or a Fund and fetches appropriate metadata.
    """
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY", "demo")
    
    # 1. Try OVERVIEW (Best for Stocks)
    overview_url = f"https://www.alphavantage.co/query?function=OVERVIEW&symbol={symbol}&apikey={api_key}"
    try:
        resp = requests.get(overview_url, timeout=10)
        data = resp.json()
        
        if data and "Name" in data and "AssetType" in data:
            if "Stock" in data["AssetType"]:
                return {
                    "type": "Stock",
                    "name": data.get("Name"),
                    "sector": data.get("Sector"),
                    "industry": data.get("Industry"),
                    "description": data.get("Description"),
                    "holdings": [] # Stocks don't have holdings
                }
    except Exception as e:
        print(f"Overview error for {symbol}: {e}")

    # 2. Try ETF_PROFILE (Best for Funds)
    etf_url = f"https://www.alphavantage.co/query?function=ETF_PROFILE&symbol={symbol}&apikey={api_key}"
    try:
        resp = requests.get(etf_url, timeout=10)
        data = resp.json()
        
        if data and "holdings" in data:
            return {
                "type": "Fund",
                "name": data.get("name", f"{symbol} Fund"),
                "holdings": [h.get("description") for h in data.get("holdings", [])[:10]],
                "sectors": data.get("sectors", []),
                "description": "ETF/Mutual Fund Profile"
            }
    except Exception as e:
        print(f"ETF Profile error for {symbol}: {e}")

    # 3. Fallback to Mock
    return get_mock_asset_info(symbol)

def get_asset_daily_performance(symbol):
    api_key = os.getenv("ALPHA_VANTAGE_API_KEY", "demo")
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={api_key}"
    try:
        resp = requests.get(url, timeout=10)
        data = resp.json()
        if "Global Quote" in data and "09. change percent" in data["Global Quote"]:
            return {
                "price": data["Global Quote"].get("05. price"),
                "change": data["Global Quote"].get("09. change percent")
            }
        return get_mock_performance(symbol)
    except:
        return get_mock_performance(symbol)

def get_mock_asset_info(symbol):
    mocks = {
        "VTI": {
            "type": "Fund",
            "name": "Vanguard Total Stock Market ETF",
            "holdings": ["Apple Inc.", "Microsoft Corp.", "Amazon.com Inc.", "NVIDIA Corp.", "Alphabet Inc."],
            "description": "Seeks to track the performance of the CRSP US Total Market Index."
        },
        "QQQ": {
            "type": "Fund",
            "name": "Invesco QQQ Trust",
            "holdings": ["Apple Inc.", "Microsoft Corp.", "Amazon.com Inc.", "NVIDIA Corp.", "Tesla Inc."],
            "description": "Tracks the Nasdaq-100 Index."
        },
        "GAIL": {
            "type": "Stock",
            "name": "GAIL (India) Limited",
            "sector": "Utilities",
            "industry": "Gas Utilities",
            "description": "The largest state-owned natural gas processing and distribution company in India."
        },
        "HDFC": {
            "type": "Stock",
            "name": "HDFC Bank Limited",
            "sector": "Financial Services",
            "industry": "Banks - Regional",
            "description": "India's largest private sector bank."
        }
    }
    
    # Generic Mock
    return mocks.get(symbol.upper(), {
        "type": "Unknown",
        "name": f"{symbol.upper()} Asset",
        "holdings": [],
        "description": "Market data unavailable for this specific ticker."
    })

def get_mock_performance(symbol):
    import random
    change = round(random.uniform(-3.0, 3.0), 2)
    return {
        "price": str(round(random.uniform(100, 2000), 2)),
        "change": f"{change}%"
    }

def get_full_asset_context(symbol):
    info = get_asset_info(symbol)
    perf = get_asset_daily_performance(symbol)
    return {
        "symbol": symbol,
        "performance": perf,
        "profile": info
    }
