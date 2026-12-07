# 🧠 NewsSense: AI Fund Intelligence

"Why is my fund down?" NewsSense connects real-time financial API data with custom crawled news intelligence to provide AI-generated market explanations for ETFs and Mutual Funds.

## 🌟 Key Features

1. **Custom News Crawler (No News APIs)**
   - **How it works:** We bypass standard news APIs (like NewsAPI or Bing) by directly tracking established RSS feeds (e.g., Yahoo Finance). `news_scraper.py` parses these feeds for URLs, then uses `beautifulsoup4` to directly scrape and extract the textual content of the articles. 
   - **Anti-Duplication:** Each article's URL acts as a distinct identifier. The crawler deduplicates articles to prevent noise.

2. **Alpha Vantage Fund Data Integration**
   - **How it works:** `alpha_vantage_client.py` taps into the Alpha Vantage `ETF_PROFILE` and `GLOBAL_QUOTE` endpoints. It extracts real-time price changes, expense ratios, AUM, sectors, and most importantly, **Top Holdings**. 
   - **Fallback Mechanism:** Free tier limits are navigated through graceful mocked fallbacks containing identical structures, ensuring the demo always functions.

3. **Advanced AI NLP Pipeline (Google Gemini)**
   - Once articles are scraped, `nlp_pipeline.py` feeds raw html/text dumps to Gemini-2.5-Flash.
   - **Outputs:**
     - Contextual 2-sentence summary.
     - Entity extraction (NER): Identifying tickers, people, and institutions.
     - Extracted keywords for semantic relationships.
     - Sentiment scoring: Mapping text out to Bullish/Bearish/Neutral scores.

4. **Fund-News Entity Correlation & QA System**
   - The NLP pipeline identifies entities (e.g., "Apple", "Federal Reserve").
   - `qa_system.py` uses the **Holdings data** from Alpha Vantage to match against the extracted entities. If an ETF drops, and the News Corpus contains bearish sentiment regarding its top holdings (e.g., Apple), the Gemini model mathematically reasons out the correlation.
   - The result is a natural-language answer to questions like *"Why did VTI drop today?"* pointing precisely to the relevant articles.

5. **Stunning Dynamic Visual UI**
   - Built with Vanilla JS & CSS, integrating modern **Glassmorphism**, ambient pulse backgrounds, and responsive typography (Inter & Outfit).
   - Dynamic **Chart.js** integration provides interactive NLP Document sentiment visualization mapped directly to the queried funds.

## 🚀 How to Run

1. **Start the API Server:**
   ```bash
   uvicorn main:app --reload
   ```
2. **Open Application:** Navigate to `http://127.0.0.1:8000`

## 🧠 AI/ML Models Used
- **Google Gemini-2.5-Flash**: Used heavily in two discrete components:
  1. **Data Processing Agent:** Extracts entities, keywords, sentiment, summarization from raw messy HTML outputs.
  2. **Financial Analyst Agent:** Takes the structured news corpus and structured ETF holdings, resolving relations to answer user queries with actionable financial insight. 
