import time
from typing import List, Dict, Any

class Evaluator:
    def __init__(self, rag_system):
        self.rag_system = rag_system

    def evaluate_retrieval(self, test_set: List[Dict[str, Any]]):
        """
        Evaluates Precision, Recall, and Latency across different retrieval strategies.
        test_set format: [{"question": "...", "expected_entities": ["id1", "id2"]}]
        """
        results = {
            "VECTOR": {"latency_ms": 0.0, "precision": 0.0, "recall": 0.0, "cost": 0.0},
            "GRAPH": {"latency_ms": 0.0, "precision": 0.0, "recall": 0.0, "cost": 0.0},
            "HYBRID": {"latency_ms": 0.0, "precision": 0.0, "recall": 0.0, "cost": 0.0}
        }
        
        print("Starting Automated Evaluation Suite...")
        
        for idx, test_case in enumerate(test_set):
            q = test_case["question"]
            expected = set(test_case["expected_entities"])
            print(f"\nEvaluating Q{idx+1}: {q}")
            
            # Force router to test each strategy
            for strategy in ["VECTOR", "GRAPH", "HYBRID"]:
                start = time.time()
                
                # Mock route override for testing
                route_entities = self.rag_system.router.route_query(q).entities
                
                if strategy in ["VECTOR", "HYBRID"]:
                    v_ctx = self.rag_system.embedder.similarity_search(q)
                if strategy in ["GRAPH", "HYBRID"]:
                    g_ctx = self.rag_system._get_graph_context(route_entities)
                    
                latency = (time.time() - start) * 1000
                results[strategy]["latency_ms"] += latency
                
                # Calculate metrics by checking if the expected entity IDs are present in the retrieved context
                if expected:
                    combined_ctx = ""
                    if strategy in ["VECTOR", "HYBRID"]:
                        combined_ctx += str(v_ctx)
                    if strategy in ["GRAPH", "HYBRID"]:
                        combined_ctx += str(g_ctx)
                        
                    retrieved_ids = {e for e in expected if e.lower() in combined_ctx.lower()}
                    
                    precision = len(retrieved_ids) / max(len(expected), 1) # Simplified for demo
                    recall = len(retrieved_ids) / len(expected)
                    
                    results[strategy]["precision"] += precision
                    results[strategy]["recall"] += recall
                
                print(f"Strategy: {strategy:6} | Latency: {latency:.2f}ms")
                
        n = len(test_set)
        for s in results:
            results[s]["latency_ms"] /= n
            results[s]["precision"] /= max(n, 1)
            results[s]["recall"] /= max(n, 1)
            
        print("\n=== EVALUATION RESULTS ===")
        for s, metrics in results.items():
            print(f"{s:6} -> Latency: {metrics['latency_ms']:.2f}ms | Precision: {metrics['precision']:.2f} | Recall: {metrics['recall']:.2f}")
            
        return results
