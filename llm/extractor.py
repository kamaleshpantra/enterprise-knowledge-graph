import json
import os
import sys
from typing import Optional

from langchain_ollama import ChatOllama
# Adjusting to ChatGroq or others based on config is easy, default to ollama for now
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.exceptions import OutputParserException

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ontology.schema import KnowledgeGraph
from config.settings import settings

EXTRACTION_PROMPT = """
You are an expert Enterprise Knowledge Graph extraction system.
Extract an enterprise Knowledge Graph (Entities, Relationships, Events) from the following Slack thread.

ONTOLOGY RULES:
1. ENTITY TYPES ALLOWED: Employee, Team, Project, Technology, Repository, PullRequest, Deployment, Incident, Decision, Meeting, Sprint, API, Database, Document, SlackChannel, Customer, BusinessProcess
2. RELATIONSHIP TYPES ALLOWED: WORKS_ON, USES, REVIEWS, AUTHORED, APPROVED_BY, MENTIONS, DEPLOYS, CAUSES, FIXES, CREATES, PART_OF, BELONGS_TO, PARTICIPATED_IN, ATTACHED_TO, DISCUSSES, TRIGGERED, IMPLEMENTS, DEPENDS_ON, CONNECTED_TO, HOSTED_ON
3. EVENT TYPES ALLOWED: SystemFailure, DeploymentTriggered, CodeMerged, MeetingHeld, DecisionMade, AlertFired

EXTRACTION RULES:
1. Extract ALL relevant entities representing real business concepts.
2. Resolve coreferences (e.g. if 'I' is Bob, link to Bob).
3. Do NOT create nodes for timestamps, versions, URLs, numbers. Add these to the 'properties' dictionary of the relevant Entity, Relationship, or Event.
4. For Relationships, include a 'confidence' score (0.0 to 1.0) inside its 'properties' dictionary.
5. Capture key actions as Events (e.g. 'CodeMerged', 'SystemFailure') and link the involved entity IDs.

OUTPUT FORMAT:
{format_instructions}

SLACK THREAD:
{thread_context}
"""

class LLMExtractor:
    def __init__(self):
        # Initialize based on centralized settings
        if settings.llm_provider == "groq" and settings.groq_api_key:
            from langchain_groq import ChatGroq
            self.llm = ChatGroq(
                model=settings.llm_model, 
                temperature=settings.llm_temperature,
                api_key=settings.groq_api_key
            )
        else:
            self.llm = ChatOllama(
                model=settings.llm_model, 
                format="json", 
                temperature=settings.llm_temperature
            )
            
        self.parser = JsonOutputParser(pydantic_object=KnowledgeGraph)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", EXTRACTION_PROMPT)
        ])
        
        self.chain = self.prompt | self.llm | self.parser

    def extract_graph(self, thread_context: str) -> Optional[KnowledgeGraph]:
        """Runs the LLM chain to extract the graph and validates against the schema."""
        try:
            result_dict = self.chain.invoke({
                "thread_context": thread_context,
                "format_instructions": self.parser.get_format_instructions()
            })
            kg = KnowledgeGraph(**result_dict)
            return kg
        except OutputParserException as e:
            print(f"Failed to parse LLM output: {e}")
            return None
        except Exception as e:
            print(f"Extraction error: {e}")
            return None
