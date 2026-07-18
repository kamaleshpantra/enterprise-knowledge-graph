import os
import sys
from dotenv import load_dotenv

# Load env before importing modules
load_dotenv()

from config.settings import settings
from ingestion.slack_parser import SlackParser
from llm.extractor import LLMExtractor
from graph.builder import GraphBuilder
from retrieval.embedder import IntelligentEmbedder
from ontology.schema import EntityType, EventType

def main():
    print("==================================================")
    print("Enterprise Knowledge Graph - Ingestion Pipeline")
    print("==================================================\n")
    
    print(f"Using LLM Provider: {settings.llm_provider.upper()} ({settings.llm_model})")
    print(f"Using Neo4j AuraDB: {settings.neo4j_uri}\n")
    
    # 1. Initialize components
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    parser = SlackParser(data_dir)
    extractor = LLMExtractor()
    embedder = IntelligentEmbedder()
    graph_builder = GraphBuilder()
    
    # 2. Setup Neo4j Schema
    import typing
    entity_types = list(typing.get_args(EntityType))
    event_types = list(typing.get_args(EventType))
    print("Setting up Graph Schema...")
    graph_builder.setup_schema(entity_types, event_types)
    
    # 3. Load threads
    print("\nLoading Slack Threads...")
    threads = parser.load_and_group_threads()
    print(f"Found {len(threads)} conversation threads.")
    
    # 4. Process each thread
    for thread_ts, thread_data in threads.items():
        print(f"\nProcessing Thread {thread_ts}...")
        
        # In a full enterprise setting, we would check if `thread_data['hash']` is already in Neo4j here
        
        # 4a. Embed the thread for Vector RAG
        print(" -> Generating Vector Embeddings...")
        embedder.index_thread_summary(
            thread_data["text_block"], 
            metadata={"thread_ts": thread_ts, "hash": thread_data["hash"]}
        )
        
        # 4b. Extract Entities, Relationships, and Events
        print(" -> Extracting Knowledge Graph via LLM...")
        kg = extractor.extract_graph(thread_data["text_block"])
        
        if not kg:
            print(" -> Extraction failed for this thread. Skipping graph ingestion.")
            continue
            
        print(f" -> Found {len(kg.entities)} Entities, {len(kg.relationships)} Relationships, {len(kg.events)} Events.")
        
        # 4c. Upsert to Neo4j
        print(" -> Pushing to Neo4j AuraDB...")
        graph_builder.ingest_graph(kg)
        
    # Cleanup
    graph_builder.close()
    print("\n==================================================")
    print("Ingestion Complete! The Enterprise Knowledge Graph is ready.")
    print("You can now run: python api/main.py or streamlit run frontend/app.py")

if __name__ == "__main__":
    main()
