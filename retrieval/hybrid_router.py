import os
import sys
from typing import List, Literal, Tuple
from pydantic import BaseModel, Field

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import settings

RouteDecision = Literal["VECTOR", "GRAPH", "HYBRID"]

class RouterOutput(BaseModel):
    entities: List[str] = Field(description="List of exact entity IDs or names mentioned in the query. Empty if none.")
    strategy: RouteDecision = Field(description="The chosen retrieval strategy.")

ROUTER_PROMPT = """
You are an intelligent query router for an Enterprise Knowledge Management System.
Given a user's question, you must decide how to retrieve the information.

STRATEGY RULES:
- VECTOR: Use this if the question is general, asks for a summary of a conversation, or doesn't mention specific entities. (e.g., "What was the general consensus on the new deployment process?")
- GRAPH: Use this if the question asks about relationships, dependencies, or chains of events. (e.g., "What services depend on the auth-service?")
- HYBRID: Use this if the question asks for details about a specific entity AND its relationships. (e.g., "What was the issue with the payment-gateway deployment and who fixed it?")

Extract any specific Entities (Projects, Services, People, Incidents, etc.) mentioned.

OUTPUT FORMAT:
{format_instructions}

USER QUESTION:
{question}
"""

class HybridRouter:
    def __init__(self):
        # We can use the same LLM settings
        if settings.llm_provider == "groq" and settings.groq_api_key:
            from langchain_groq import ChatGroq
            self.llm = ChatGroq(model=settings.llm_model, temperature=0, api_key=settings.groq_api_key)
        else:
            self.llm = ChatOllama(model=settings.llm_model, format="json", temperature=0)
            
        self.parser = JsonOutputParser(pydantic_object=RouterOutput)
        self.prompt = ChatPromptTemplate.from_messages([("system", ROUTER_PROMPT)])
        self.chain = self.prompt | self.llm | self.parser

    def route_query(self, question: str) -> RouterOutput:
        """Analyzes the query and returns the extraction entities and routing strategy."""
        try:
            result = self.chain.invoke({
                "question": question,
                "format_instructions": self.parser.get_format_instructions()
            })
            return RouterOutput(**result)
        except Exception as e:
            print(f"Routing failed, falling back to HYBRID: {e}")
            return RouterOutput(entities=[], strategy="HYBRID")
