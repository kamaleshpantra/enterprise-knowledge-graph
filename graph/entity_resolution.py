from typing import List, Dict
import re

class EntityResolutionEngine:
    def __init__(self):
        # In a full enterprise system, this could use an LLM or vector similarity.
        # For lower latency and cost, we use rule-based normalization first.
        self.aliases: Dict[str, str] = {}
        
    def _normalize_name(self, name: str) -> str:
        """Standardize casing, strip punctuation, remove common prefixes."""
        name = name.strip()
        
        # Remove common prefixes like 'Project '
        name = re.sub(r'^Project\s+', '', name, flags=re.IGNORECASE)
        
        return name.lower()

    def resolve(self, entity_id: str, entity_name: str, entity_type: str) -> str:
        """
        Returns a canonical ID for the entity to prevent duplicates 
        (e.g. 'Project Zeus' and 'Zeus' map to the same ID).
        """
        norm_name = self._normalize_name(entity_name)
        
        # If we already have a canonical ID for this normalized name, return it
        cache_key = f"{entity_type}::{norm_name}"
        if cache_key in self.aliases:
            return self.aliases[cache_key]
            
        # Otherwise, the provided ID is the canonical one, save it
        self.aliases[cache_key] = entity_id
        return entity_id

    def deduplicate_graph(self, kg) -> None:
        """In-place deduplication of the KnowledgeGraph object."""
        resolved_entities = {}
        id_mapping = {}
        
        for entity in kg.entities:
            canonical_id = self.resolve(entity.id, entity.name, entity.type)
            id_mapping[entity.id] = canonical_id
            
            if canonical_id not in resolved_entities:
                entity.id = canonical_id
                resolved_entities[canonical_id] = entity
            else:
                # Merge properties if it's a duplicate
                resolved_entities[canonical_id].properties.update(entity.properties)
                
        kg.entities = list(resolved_entities.values())
        
        # Update relationships to point to canonical IDs
        for rel in kg.relationships:
            rel.source_id = id_mapping.get(rel.source_id, rel.source_id)
            rel.target_id = id_mapping.get(rel.target_id, rel.target_id)
            
        # Update events
        for event in kg.events:
            event.involved_entities = list(set([
                id_mapping.get(eid, eid) for eid in event.involved_entities
            ]))
