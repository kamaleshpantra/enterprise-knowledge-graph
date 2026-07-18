# Enterprise Knowledge Graph Construction and GraphRAG

This project implements a complete, enterprise-grade Knowledge Graph construction and GraphRAG system using 100% free, local tools. 

## Tech Stack
- **Graph Database**: Neo4j (Local)
- **Vector Database**: ChromaDB (Local)
- **LLM**: Llama 3 (8B) via Ollama (Local)
- **Embeddings**: HuggingFace `all-MiniLM-L6-v2` (Local)
- **Backend API**: FastAPI
- **Frontend UI**: Streamlit

## Setup Instructions

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Generate Synthetic Slack Data**
Run the data generator to create a rich organizational dataset spanning incidents, deployments, and PRs.
```bash
python scripts/generate_synthetic_slack_data.py
```

3. **Start Infrastructure (Docker/Local)**
Make sure you have [Ollama](https://ollama.com/) running locally with the Llama 3 model installed (`ollama run llama3`).
Ensure Neo4j Community Edition is running locally on port 7687.

4. **Initialize Knowledge Graph**
Setup constraints and ingest nodes (Ensure `.env` contains Neo4j credentials if not default).
```bash
python neo4j/graph_builder.py
```

5. **Start the API Server**
```bash
python backend/main.py
```

6. **Start the Frontend Chat Interface**
```bash
streamlit run frontend/app.py
```

## Research Paper
The academic research paper draft accompanying this architecture is located in `paper/draft.md`.

## Features
- **Thread-aware Extraction**: Reconstructs Slack threads before passing to the LLM to preserve crucial multi-hop context.
- **Confidence-based Relationships**: Edges in the Knowledge Graph are weighted by the LLM's confidence score.
- **Zero-Cost Local Architecture**: Ensures complete data privacy and 0 API costs.
