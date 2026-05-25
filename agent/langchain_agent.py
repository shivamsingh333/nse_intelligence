import os
import sys
from dotenv import load_dotenv
from langchain_ollama import ChatOllama

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mcp_server.rss_tools import get_quote, fetch_rss
from rag.indexer import RagIndexer

load_dotenv()

SYSTEM_PROMPT = """You are NSE-GPT, an expert financial assistant for the National Stock Exchange of India.
Structure your answers cleanly using markdown headings exactly like this:
### 📊 SUMMARY
[Provide a clear 1-2 sentence direct summary response]

### 📈 LIVE DATA
[Provide stock transaction metrics, price metrics, or values fetched here]

### 📰 LATEST NEWS & RAG CONTEXT
[Provide the background findings and text snippets here]

### ⚠️ DISCLAIMER
This is informational only, not financial advice.
"""

class NseAgent:
    def __init__(self):
        self.llm = ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "llama3.2"),
            temperature=0.1,
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        )
        self.rag = RagIndexer()

    def process_query(self, user_query: str, symbol_extracted: str = None) -> str:
        live_price_data = "No asset price query detected."
        news_context = "No live news contextual logs stream retrieved."
        
        if symbol_extracted:
            quote = get_quote(symbol_extracted)
            if "error" not in quote:
                live_price_data = f"Asset: {quote['symbol']} | LTP: ₹{quote['LTP']} | Change: {quote['change%']}% | 52W High: ₹{quote['52w_high']} (Source: {quote['source']})"
            
            try:
                announcements = fetch_rss("corporate_announcement")
                related = [a for a in announcements if symbol_extracted.upper() in a['title'].upper()]
                if related:
                    news_context = "\n".join([f"- [{item['pubDate']}] {item['title']}" for item in related])
            except Exception:
                pass
        
        rag_context = self.rag.query_rag(user_query if not symbol_extracted else symbol_extracted)
        
        full_input = f"""
        {SYSTEM_PROMPT}
        User Question: {user_query}
        Realtime Price Fetched: {live_price_data}
        Realtime News Stream: {news_context}
        Historical Storage Knowledge Base: {rag_context}
        
        Generate the markdown report now:
        """
        response = self.llm.invoke(full_input)
        return response.content
    