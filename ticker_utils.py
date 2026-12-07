import google.genai as genai
import os
import json

def extract_tickers_from_query(query):
    """
    Uses Gemini to extract financial tickers (ETFs/Funds) mentioned in a natural language query.
    """
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return []
        
    client = genai.Client(api_key=api_key)
    
    prompt = f"""
    You are a financial entity extractor. 
    Extract any stock, ETF, or Mutual Fund tickers from the following user query.
    If names of funds are mentioned (like "Vanguard Total Stock Market"), convert them to their common tickers (like "VTI").
    
    User Query: "{query}"
    
    Format your response EXACTLY as a JSON array of strings:
    ["TICKER1", "TICKER2"]
    
    If no tickers are found, return an empty array [].
    Do not output markdown code blocks. Just the raw JSON array.
    """
    
    import time
    max_retries = 3
    for attempt in range(max_retries):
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
                
            tickers = json.loads(text)
            if isinstance(tickers, list):
                return [t.upper() for t in tickers]
            return []
        except Exception as e:
            if "429" in str(e) or "ResourceExhausted" in str(e):
                if attempt < max_retries - 1:
                    print(f"Rate limited on ticker extraction (429). Retrying in {5 * (attempt + 1)} seconds...")
                    time.sleep(5 * (attempt + 1))
                else:
                    print(f"Error extracting tickers after retries: {e}")
            else:
                print(f"Error extracting tickers: {e}")
                break
    return []
