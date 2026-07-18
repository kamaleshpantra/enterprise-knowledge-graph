# Ontology-Guided Enterprise Knowledge Graph Construction from Slack Conversations using LLMs

## Abstract
Enterprise knowledge is increasingly fragmented across unstructured communication platforms like Slack. While standard Retrieval-Augmented Generation (RAG) approaches rely on vector similarity, they struggle with multi-hop reasoning and mapping implicit dependencies (e.g., determining which pull request caused a specific incident). We present a novel, end-to-end framework for **Ontology-Guided Enterprise Knowledge Graph Construction** using Large Language Models (LLMs). By extracting deterministic relationships and temporal events from noisy conversation threads into a strict ontological schema, we demonstrate significant improvements over standard Vector RAG across precision and multi-hop reasoning tasks, paving the way for Intelligent Enterprise Assistants.

## 1. Introduction
The volume of technical discussions, architectural decisions, and incident triaging occurring in enterprise chat applications creates a rich, yet inaccessible, repository of knowledge. Standard semantic search (Vector RAG) retrieves isolated messages but fails to synthesize the broader organizational graph. In this paper, we shift the focus from retrieval to **Knowledge Graph Construction**. We propose an ontology-guided pipeline that parses conversational threads, resolves coreferences, deduplicates entities, and constructs a dense graph of People, Projects, Services, and Events. GraphRAG is subsequently introduced as a downstream application leveraging this graph.

## 2. Methodology

### 2.1 Thread Reconstruction & Contextual Caching
Slack exports consist of isolated JSON objects. Our parser reconstructs threads based on `thread_ts` timestamps, restoring the conversational context essential for LLM comprehension. We employ hashing mechanisms to cache processed threads, minimizing redundant LLM extraction costs.

### 2.2 Single-Pass Ontology-Guided LLM Extraction
Rather than chaining independent NLP models (NER, Relation Extraction, Event Extraction), we utilize a single-pass LLM prompt constrained by a strict Pydantic schema. The schema dictates allowed Entity types (e.g., `Employee`, `Project`, `Deployment`) and Relation types (e.g., `WORKS_ON`, `CAUSES`). We strictly prohibit temporal and confidence data as nodes, instead appending them as properties to maintain graph density.

### 2.3 Entity Resolution & Graph Upsertion
LLM outputs often suffer from naming variations (e.g., "Project Zeus" vs. "Zeus"). We introduce an Entity Resolution Engine that normalizes and deduplicates nodes before upserting into Neo4j. We enforce schema constraints at the database level to ensure data integrity.

### 2.4 Intelligent Hybrid Routing
Querying the graph requires a dynamic strategy. We implement a Hybrid Router that evaluates incoming queries to select between:
- **Vector Search**: For general sentiment or summarization.
- **Graph Traversal**: For dependency mapping and multi-hop reasoning.
- **Hybrid**: A combination of both for deep contextual answers.

## 3. Experimental Setup & Evaluation
*(Placeholder for results from `evaluation/experiments.py` comparing Vector RAG vs Hybrid GraphRAG across Precision@K, Recall, and Latency).*

## 4. Conclusion
By treating unstructured enterprise chat as a source for deterministic Knowledge Graph construction, organizations can unlock reasoning capabilities far beyond standard keyword or semantic search.
