import os
import sys
import chromadb
from chromadb.utils import embedding_functions
import feedparser
from dotenv import load_dotenv
from loguru import logger

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv()

CHROMA_DIR = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")
OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

class RagIndexer:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_DIR)
        self.embedding_fn = embedding_functions.OllamaEmbeddingFunction(
            url=f"{OLLAMA_URL}/api/embeddings",
            model_name="nomic-embed-text"
        )
        self.collection = self.client.get_or_create_collection(
            name="nse_rss_corpus", 
            embedding_function=self.embedding_fn
        )

    def index_all_feeds(self):
        logger.info("Syncing active corporate feeds to local database store...")
        feeds = {
            "corporate_announcement": "https://nsearchives.nseindia.com/content/RSS/corporate_announcement.xml",
            "financial_results": "https://nsearchives.nseindia.com/content/RSS/financial_results.xml"
        }
        
        for category, url in feeds.items():
            try:
                parsed = feedparser.parse(url)
                for idx, entry in enumerate(parsed.entries[:15]):
                    doc_id = f"{category}_{idx}"
                    text_content = f"Title: {entry.get('title')}\nDetails: {entry.get('description')}"
                    self.collection.upsert(
                        documents=[text_content],
                        metadatas=[{"category": category, "pubDate": entry.get("published", ""), "source": url}],
                        ids=[doc_id]
                    )
            except Exception as e:
                logger.error(f"Error compiling feed data: {e}")
        logger.info("ChromaDB vector synchronizations successfully written.")

    def query_rag(self, query_text: str, n_results: int = 2):
        results = self.collection.query(query_texts=[query_text], n_results=n_results)
        formatted_context = []
        if results and results['documents'] and len(results['documents']) > 0:
            for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
                formatted_context.append(f"[{meta['pubDate']}] {doc}")
        return "\n\n".join(formatted_context) if formatted_context else "No prior history database records found."

if __name__ == "__main__":
    indexer = RagIndexer()
    indexer.index_all_feeds()