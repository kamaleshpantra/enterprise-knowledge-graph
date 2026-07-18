import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from retrieval.graphrag import GraphRAG
from evaluation.metrics import Evaluator

def run_experiments():
    print("==================================================")
    print("Enterprise Knowledge Graph - Experiments Suite")
    print("==================================================\n")
    
    try:
        rag = GraphRAG()
    except Exception as e:
        print(f"Make sure Neo4j is running. Error: {e}")
        return

    evaluator = Evaluator(rag)
    
    # Ground truth test set designed to test reasoning
    test_set = [
        {
            "question": "What services might break if Project Zeus goes down?",
            "expected_entities": ["recommendation-engine", "data-pipelines"]
        },
        {
            "question": "Who approved the PR that caused INC-402?",
            "expected_entities": ["U01", "backend-monorepo"]
        },
        {
            "question": "What was the general sentiment about the new deployment process?",
            "expected_entities": []
        }
    ]
    
    evaluator.evaluate_retrieval(test_set)

if __name__ == "__main__":
    run_experiments()
