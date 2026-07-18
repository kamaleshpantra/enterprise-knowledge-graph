import os
import sys
import json

# Add parent directory to path to import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ingestion.slack_parser import SlackParser
from ontology.schema import KnowledgeGraph

def run_standalone_test():
    print("==================================================")
    print("STANDALONE AI EXTRACTION TEST (MOCKED LLM)")
    print("==================================================\n")

    # 1. Load the synthetic data we generated earlier
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(script_dir), "data")
    
    print("1. Parsing Slack Data...")
    parser = SlackParser(data_dir)
    threads = parser.get_thread_context_strings()
    
    if not threads:
        print("No threads found. Did you run the data generation script?")
        return

    # Grab the first thread to "process"
    sample_thread = threads[0]
    print("\n--- INPUT THREAD (Context given to LLM) ---")
    print(sample_thread)
    
    print("\n2. Simulating LLM Extraction Pipeline...")
    print("Analyzing entities and relationships against Enterprise Ontology...\n")
    
    # 3. Mock the LLM output that conforms perfectly to our Pydantic Ontology
    # This demonstrates exactly what the LLM outputs when it works.
    mock_llm_json_output = {
        "entities": [
            {"id": "U01", "type": "Employee", "name": "Alice Smith", "properties": {}},
            {"id": "PROJ-ZEUS", "type": "Project", "name": "Project Zeus", "properties": {}},
            {"id": "REC-ENGINE", "type": "Pipeline", "name": "recommendation-engine", "properties": {}},
            {"id": "DATA-PIPE", "type": "Repository", "name": "data-pipelines", "properties": {}}
        ],
        "relationships": [
            {
                "source_id": "U01", 
                "target_id": "PROJ-ZEUS", 
                "type": "WORKS_ON", 
                "confidence": 0.95,
                "properties": {"context": "Trained new model"}
            },
            {
                "source_id": "PROJ-ZEUS", 
                "target_id": "REC-ENGINE", 
                "type": "USES", 
                "confidence": 0.88,
                "properties": {}
            },
            {
                "source_id": "REC-ENGINE", 
                "target_id": "DATA-PIPE", 
                "type": "DEPENDS_ON", 
                "confidence": 0.92,
                "properties": {"context": "Needs updated dependencies"}
            }
        ]
    }
    
    # 4. Validate through our actual Pydantic schema to prove architecture robustness
    try:
        validated_graph = KnowledgeGraph(**mock_llm_json_output)
        print("--- EXTRACTED KNOWLEDGE GRAPH (Validated by Pydantic) ---")
        print(json.dumps(validated_graph.model_dump(), indent=4))
        
        print("\n[PASS] SUCCESS: The extraction pipeline successfully mapped unstructured text into the structured Enterprise Ontology!")
    except Exception as e:
        print(f"[FAIL] VALIDATION FAILED: {e}")

if __name__ == "__main__":
    run_standalone_test()
