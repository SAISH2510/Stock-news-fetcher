import os
import finnhub
from database import get_db_connection
from dotenv import load_dotenv

load_dotenv()

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")

# Note: We use basic requests if finnhub client fails or for direct endpoints if needed,
# but finnhub-python client is good.
try:
    finnhub_client = finnhub.Client(api_key=FINNHUB_API_KEY)
except Exception:
    finnhub_client = None

def fetch_etf_data(tickers):
    """
    Fetch ETF price data from Finnhub and store in DB.
    """
    if not finnhub_client:
        print("Finnhub client not initialized. Check API key.")
        return

    conn = get_db_connection()
    c = conn.cursor()

    for ticker in tickers:
        try:
            quote = finnhub_client.quote(ticker)
            # quote returns: c (current price), d (change), dp (percent change), h (high), l (low), o (open), pc (previous close)
            price = quote.get('c', 0.0)
            change_24h = quote.get('d', 0.0)
            
            c.execute('''
                INSERT INTO etf_data (ticker, price, change_24h, last_updated)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(ticker) DO UPDATE SET
                    price=excluded.price,
                    change_24h=excluded.change_24h,
                    last_updated=CURRENT_TIMESTAMP
            ''', (ticker, price, change_24h))
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    fetch_etf_data(["QQQ", "SPY"])
