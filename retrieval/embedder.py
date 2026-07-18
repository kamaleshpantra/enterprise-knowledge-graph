import os
import sys
from typing import List, Dict, Any
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import settings

class IntelligentEmbedder:
    """
    Handles embeddings for the retrieval layer.
    As per architecture rules, we do NOT embed raw Slack messages.
    Instead, we embed Thread Summaries and Entity Knowledge Summaries.
    """
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name=settings.embedding_model)
        
        # We use a single Chroma instance with different collections
        self.thread_store = Chroma(
            collection_name="thread_summaries",
            embedding_function=self.embeddings,
            persist_directory=settings.chroma_persist_dir
        )
        
    def index_thread_summary(self, text_block: str, metadata: Dict[str, Any]):
        """
        Indexes a summarized version of a thread (or the full block if short).
        In a full implementation, we would summarize `text_block` with an LLM first.
        """
        self.thread_store.add_texts(texts=[text_block], metadatas=[metadata])
        
    def similarity_search(self, query: str, k: int = 3) -> str:
        """Retrieves semantic context from ChromaDB."""
        docs = self.thread_store.similarity_search(query, k=k)
        return "\n\n".join([d.page_content for d in docs])
