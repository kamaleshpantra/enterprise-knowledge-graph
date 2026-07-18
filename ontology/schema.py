from typing import List, Literal, Optional, Any, Dict
from pydantic import BaseModel, Field

# ---------------------------------------------------------
# Entity Definition
# ---------------------------------------------------------

EntityType = Literal[
    "Employee", "Team", "Project", "Technology", "Repository", 
    "PullRequest", "Deployment", "Incident", "Decision", 
    "Meeting", "Sprint", "API", "Database", "Document", 
    "SlackChannel", "Customer", "BusinessProcess"
]

class Entity(BaseModel):
    id: str = Field(..., description="Unique canonical identifier (e.g., 'U01', 'auth-service', 'Project Zeus')")
    type: EntityType = Field(..., description="The type of the entity")
    name: str = Field(..., description="The canonical name of the entity")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Metadata properties (e.g., versions, URLs, descriptions)")

# ---------------------------------------------------------
# Relationship Definition
# ---------------------------------------------------------

RelationType = Literal[
    "WORKS_ON", "USES", "REVIEWS", "AUTHORED", "APPROVED_BY", 
    "MENTIONS", "DEPLOYS", "CAUSES", "FIXES", "CREATES", 
    "PART_OF", "BELONGS_TO", "PARTICIPATED_IN", "ATTACHED_TO", 
    "DISCUSSES", "TRIGGERED", "IMPLEMENTS", "DEPENDS_ON", 
    "CONNECTED_TO", "HOSTED_ON"
]

class Relationship(BaseModel):
    source_id: str = Field(..., description="ID of the source entity")
    target_id: str = Field(..., description="ID of the target entity")
    type: RelationType = Field(..., description="The type of the relationship")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Metadata including LLM 'confidence' score and context")

# ---------------------------------------------------------
# Event Definition (New for Redesign)
# ---------------------------------------------------------

EventType = Literal[
    "SystemFailure", "DeploymentTriggered", "CodeMerged", 
    "MeetingHeld", "DecisionMade", "AlertFired"
]

class Event(BaseModel):
    id: str = Field(..., description="Unique event identifier")
    type: EventType = Field(..., description="Type of the event")
    description: str = Field(..., description="Summary of what happened")
    involved_entities: List[str] = Field(default_factory=list, description="IDs of entities involved in this event")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Metadata such as timestamp, duration, or outcomes")

# ---------------------------------------------------------
# Unified Knowledge Graph Container
# ---------------------------------------------------------

class KnowledgeGraph(BaseModel):
    entities: List[Entity] = Field(default_factory=list, description="List of extracted enterprise entities")
    relationships: List[Relationship] = Field(default_factory=list, description="List of structured relationships between entities")
    events: List[Event] = Field(default_factory=list, description="List of temporal events linking multiple entities")
