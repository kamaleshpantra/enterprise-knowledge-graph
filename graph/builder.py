from typing import List
from neo4j import GraphDatabase
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ontology.schema import KnowledgeGraph, EntityType, EventType
from graph.entity_resolution import EntityResolutionEngine
from config.settings import settings

class GraphBuilder:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.neo4j_uri, 
            auth=(settings.neo4j_user, settings.neo4j_password)
        )
        self.resolver = EntityResolutionEngine()

    def close(self):
        self.driver.close()

    def setup_schema(self, entity_types: List[str], event_types: List[str]):
        """Creates uniqueness constraints for all node types to ensure fast upserts."""
        with self.driver.session() as session:
            # Constraints for Entities
            for e_type in entity_types:
                query = f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{e_type}) REQUIRE n.id IS UNIQUE"
                try:
                    session.run(query)
                except Exception as e:
                    print(f"Skipping constraint for {e_type}: {e}")
            
            # Constraints for Events
            for ev_type in event_types:
                query = f"CREATE CONSTRAINT IF NOT EXISTS FOR (n:{ev_type}) REQUIRE n.id IS UNIQUE"
                try:
                    session.run(query)
                except Exception as e:
                    print(f"Skipping constraint for {ev_type}: {e}")
                    
            print("Graph schema constraints applied.")

    def ingest_graph(self, kg: KnowledgeGraph):
        """Deduplicates and upserts the knowledge graph into Neo4j."""
        
        # 1. Resolve & Deduplicate
        self.resolver.deduplicate_graph(kg)
        
        with self.driver.session() as session:
            # 2. Upsert Entities
            for entity in kg.entities:
                query = f"""
                MERGE (e:{entity.type} {{id: $id}})
                SET e.name = $name
                """
                # Note: Enterprise version would iterate and set properties dynamically
                # e += $properties, but keeping simple for baseline
                session.run(query, id=entity.id, name=entity.name)

            # 3. Upsert Relationships
            for rel in kg.relationships:
                query = f"""
                MATCH (source {{id: $source_id}})
                MATCH (target {{id: $target_id}})
                MERGE (source)-[r:{rel.type}]->(target)
                """
                session.run(query, source_id=rel.source_id, target_id=rel.target_id)
                
            # 4. Upsert Events and Link to Entities
            for event in kg.events:
                ev_query = f"""
                MERGE (ev:{event.type} {{id: $id}})
                SET ev.description = $desc
                """
                session.run(ev_query, id=event.id, desc=event.description)
                
                # Link involved entities to this event
                for ent_id in event.involved_entities:
                    link_query = f"""
                    MATCH (ev:{event.type} {{id: $ev_id}})
                    MATCH (ent {{id: $ent_id}})
                    MERGE (ent)-[:PARTICIPATED_IN]->(ev)
                    """
                    session.run(link_query, ev_id=event.id, ent_id=ent_id)

        print(f"Ingested {len(kg.entities)} entities, {len(kg.relationships)} relationships, {len(kg.events)} events.")

if __name__ == "__main__":
    import typing
    entity_types = list(typing.get_args(EntityType))
    event_types = list(typing.get_args(EventType))
    
    builder = GraphBuilder()
    try:
        builder.setup_schema(entity_types, event_types)
    except Exception as e:
        print(f"Failed to connect to Neo4j. Error: {e}")
    finally:
        builder.close()
