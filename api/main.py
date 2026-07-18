from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from retrieval.graphrag import GraphRAG
from config.settings import settings

app = FastAPI(
    title="Enterprise Knowledge Graph API",
    description="Intelligent Hybrid GraphRAG for Enterprise Data",
    version="2.0.0"
)

# Dependency injection for GraphRAG
def get_graphrag():
    try:
        # In a real production system, this would be a singleton or connection pool
        return GraphRAG()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Failed to initialize GraphRAG: {e}")

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    question: str
    answer: str

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "llm_provider": settings.llm_provider,
        "embedding_model": settings.embedding_model
    }

@app.post("/ask", response_model=QueryResponse)
def ask_question(request: QueryRequest, rag_system: GraphRAG = Depends(get_graphrag)):
    try:
        answer = rag_system.answer(request.question)
        return QueryResponse(question=request.question, answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
