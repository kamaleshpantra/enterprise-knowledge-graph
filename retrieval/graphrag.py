import os
import sys
from typing import List
from neo4j import GraphDatabase

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import settings
from retrieval.embedder import IntelligentEmbedder
from retrieval.hybrid_router import HybridRouter

class GraphRAG:
    """
    Enterprise-Grade Hybrid GraphRAG.
    Implements intelligent routing, optimized embedding retrieval, and graph traversals.
    """
    def __init__(self):
        self.embedder = IntelligentEmbedder()
        self.router = HybridRouter()
        
        self.driver = GraphDatabase.driver(
            settings.neo4j_uri, 
            auth=(settings.neo4j_user, settings.neo4j_password)
        )
        
        if settings.llm_provider == "groq" and settings.groq_api_key:
            from langchain_groq import ChatGroq
            self.llm = ChatGroq(model=settings.llm_model, temperature=settings.llm_temperature, api_key=settings.groq_api_key)
        else:
            self.llm = ChatOllama(model=settings.llm_model, temperature=settings.llm_temperature)
            
        self.qa_prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an Enterprise Knowledge Assistant.
            Answer the user's question based on the provided context.
            
            VECTOR CONTEXT (Thread Summaries):
            {vector_context}
            
            GRAPH CONTEXT (Entity Relationships & Events):
            {graph_context}
            """),
            ("human", "{question}")
        ])
        
        self.qa_chain = self.qa_prompt | self.llm

    def _get_graph_context(self, entities: List[str]) -> str:
        """Optimized Neo4j Traversal prioritizing business logic and events."""
        if not entities:
            return "No specific entities identified for graph traversal."
            
        context_lines = []
        with self.driver.session() as session:
            for entity in entities:
                # 1. Fetch direct relationships
                rel_query = """
                MATCH (e {id: $entity_id})-[r]-(connected)
                RETURN e.id AS src, type(r) AS rel, connected.id AS tgt
                LIMIT 20
                """
                try:
                    res = session.run(rel_query, entity_id=entity)
                    for record in res:
                        context_lines.append(f"{record['src']} -> {record['rel']} -> {record['tgt']}")
                except Exception:
                    pass
                    
                # 2. Fetch Events involving this entity
                ev_query = """
                MATCH (e {id: $entity_id})-[:PARTICIPATED_IN]->(ev)
                RETURN labels(ev)[0] AS ev_type, ev.description AS desc
                LIMIT 5
                """
                try:
                    res = session.run(ev_query, entity_id=entity)
                    for record in res:
                        context_lines.append(f"Event [{record['ev_type']}]: {record['desc']}")
                except Exception:
                    pass
                    
        return "\n".join(set(context_lines))

    def answer(self, question: str) -> str:
        """Intelligent Hybrid Retrieval Pipeline."""
        print(f"Analyzing query: {question}")
        
        route = self.router.route_query(question)
        print(f"Router Decision: Strategy={route.strategy}, Entities={route.entities}")
        
        vector_context = "Not requested by router."
        graph_context = "Not requested by router."
        
        if route.strategy in ["VECTOR", "HYBRID"]:
            vector_context = self.embedder.similarity_search(question)
            
        if route.strategy in ["GRAPH", "HYBRID"] and route.entities:
            # For GRAPH or HYBRID, we need exact entities.
            # In a full system, we'd pass these through the EntityResolutionEngine first.
            graph_context = self._get_graph_context(route.entities)
            
        print("Generating Response...")
        response = self.qa_chain.invoke({
            "vector_context": vector_context,
            "graph_context": graph_context,
            "question": question
        })
        
        return response.content

if __name__ == "__main__":
    try:
        rag = GraphRAG()
        print("GraphRAG initialized successfully.")
    except Exception as e:
        print(f"Init failed: {e}")
