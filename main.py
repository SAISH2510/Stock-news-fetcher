import os
from flask import Flask, request, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
from database import init_db
from data_fetcher import fetch_etf_data
from news_parser import parse_rss_feeds
from query_engine import process_query
from analyzer import ETF_MAPPING

app = Flask(__name__, static_folder="frontend", static_url_path="/static")

@app.route("/")
def index():
    return app.send_static_file("index.html")

# Preprocessing Job
def preprocess_job():
    print("Running preprocessing job...")
    tickers = list(ETF_MAPPING.keys())
    fetch_etf_data(tickers)
    parse_rss_feeds()
    print("Preprocessing completed.")

# Initialize scheduler
scheduler = BackgroundScheduler()
# Run every 10 minutes
scheduler.add_job(func=preprocess_job, trigger="interval", minutes=10)
scheduler.start()

# Initialize DB on startup
init_db()

@app.route("/api/query", methods=["POST"])
def handle_query():
    data = request.json
    if not data or "query" not in data:
        return jsonify({"error": "Missing 'query' field in JSON body"}), 400
        
    user_query = data["query"]
    result = process_query(user_query)
    return jsonify(result)

@app.route("/api/analysis/<ticker>", methods=["GET"])
def get_analysis(ticker):
    from analyzer import analyze_etf
    ticker = ticker.upper()
    result = analyze_etf(ticker)
    return jsonify(result)

@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({"status": "running", "message": "Financial Analysis Engine API is active."})

if __name__ == "__main__":
    # Do an initial run so we have data immediately
    preprocess_job()
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False) # use_reloader=False to prevent scheduler double-start
