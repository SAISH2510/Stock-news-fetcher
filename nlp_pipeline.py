import google.genai as genai
import json
import os

def process_article(article):
    """
    Process a single article using LLM to extract entities, sentiment, keywords, and summary.
    """
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return {"summary": "API Key missing", "sentiment": "Neutral", "entities": [], "keywords": []}
        
    client = genai.Client(api_key=api_key)
    
    prompt = f"""
    You are an expert financial NLP pipeline.
    Analyze the following news article. Note: Clean the text, extract the core information.
    
    Article Title: {article.get('title')}
    Article Content: {article.get('raw_content')}
    
    Format your response EXACTLY as a JSON object with this structure:
    {{
      "summary": "1-2 sentence contextual summary of the news",
      "sentiment": "Bearish, Bullish, or Neutral",
      "entities": ["list", "of", "named", "entities", "financial institutions", "tickers", "people"],
      "keywords": ["list", "of", "impactful", "keywords", "like", "interest rates", "inflation"]
    }}
    
    Do not output markdown code blocks. Just valid JSON.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        text = response.text.strip()
        if text.startswith('```json'):
            text = text[7:-3].strip()
        elif text.startswith('```'):
            text = text[3:-3].strip()
            
        data = json.loads(text)
        return data
    except Exception as e:
        print(f"Error processing article: {e}")
        return {
            "summary": "Error processing article.",
            "sentiment": "Neutral",
            "entities": [],
            "keywords": []
        }

def process_corpus(raw_corpus):
    import time
    processed = []
    for article in raw_corpus:
        nlp_data = process_article(article)
        processed_item = {**article, **nlp_data}
        processed.append(processed_item)
        time.sleep(4) # Respect Gemini free tier limit (15 req/min = 1 req/4 sec)
    return processed
