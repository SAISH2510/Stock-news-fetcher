import google.genai as genai
import os
import json

def answer_query(user_query, processed_corpus, fund_context_list):
    """
    Answers a natural language question based on news corpus and fund data.
    """
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return {"answer": "Gemini API Key missing.", "relevant_articles": []}
        
    client = genai.Client(api_key=api_key)
    
    # Format corpus for prompt
    corpus_text = ""
    for idx, article in enumerate(processed_corpus):
        corpus_text += f"\n[Article {idx+1}]\n"
        corpus_text += f"Title: {article.get('title')}\n"
        corpus_text += f"Summary: {article.get('summary')}\n"
        corpus_text += f"Sentiment: {article.get('sentiment')}\n"
        corpus_text += f"Entities: {', '.join(article.get('entities', []))}\n"
    
    # Format fund info
    fund_text = ""
    for f in fund_context_list:
        fund_text += f"\nFund: {f['symbol']}\nPerformance: {f['performance']}\nProfile: {json.dumps(f['profile'])}\n"
    
    prompt = f"""
    You are an AI financial analyst responding to an investor's query about their funds.
    You must use the provided Fund Information and the News Corpus to explain the situation.
    
    User Query: "{user_query}"
    
    Fund Context:
    {fund_text}
    
    News Corpus:
    {corpus_text}
    
    Task:
    Answer the user's question directly.
    Explain WHY the fund is moving (e.g. mention the exact macro events or specific holdings driving the drop/gain).
    If there is no direct news about the fund, look at the fund's top holdings or sector and connect market-wide news to those holdings.
    
    Format your response EXACTLY as a JSON object:
    {{
      "answer": "A detailed 2-3 paragraph answer explaining the reason behind the fund's performance using the provided news and fund holdings.",
      "key_drivers": ["bullet 1", "bullet 2"],
      "relevant_article_indices": [1, 3] // The indices of the articles used to answer
    }}
    
    Do not use markdown code blocks, output only the JSON object.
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
                
            data = json.loads(text)
            return data
        except Exception as e:
            if "429" in str(e) or "ResourceExhausted" in str(e):
                if attempt < max_retries - 1:
                    print(f"Rate limited (429). Retrying in {5 * (attempt + 1)} seconds...")
                    time.sleep(5 * (attempt + 1))
                else:
                    print(f"Error answering query after retries: {e}")
            else:
                print(f"Error answering query: {e}")
                break
    return {
        "answer": "Sorry, I could not process your query at this time. The AI servers are experiencing high demand.",
        "key_drivers": [],
        "relevant_article_indices": []
    }
