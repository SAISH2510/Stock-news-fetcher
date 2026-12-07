from duckduckgo_search import DDGS
from pprint import pprint

with DDGS() as ddgs:
    results = list(ddgs.news("Reliance Industries stock price news", max_results=5))
    pprint(results)
