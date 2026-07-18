from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
import os

class Settings(BaseSettings):
    # Neo4j Settings
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "password"
    
    # LLM Settings
    llm_provider: str = "ollama"  # or 'groq', 'google'
    llm_model: str = "llama-3.1-8b-instant"     # or 'llama3' for ollama
    llm_temperature: float = 0.0
    
    # Optional API Keys for Cloud deployment
    groq_api_key: Optional[str] = None
    google_api_key: Optional[str] = None
    
    # Vector DB / Embedding Settings
    embedding_model: str = "all-MiniLM-L6-v2"
    chroma_persist_dir: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 
        "data", "chroma_db"
    )
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

# Global settings instance
settings = Settings()
